// Read-only facts from the code host, through the GitHub CLI when the person is logged
// in: CI runs and merged pull requests. Every call can fail (no gh, no login,
// no GitHub remote, offline) and then returns null, and the checks fall back to what the
// repository shows. Nothing here writes to the host.
import { execFileSync } from "node:child_process";
let disabled = false;
/** `--offline`: never call the host. */
export function offline() {
    disabled = true;
}
function gh(root, args) {
    if (disabled || process.env.VQM_OFFLINE === "1")
        return null;
    try {
        const out = execFileSync("gh", args, { cwd: root, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], timeout: 20_000, maxBuffer: 16 * 1024 * 1024 });
        return JSON.parse(out);
    }
    catch {
        return null;
    }
}
const cache = new Map();
function once(key, f) {
    if (!cache.has(key))
        cache.set(key, f());
    return cache.get(key);
}
/** The default branch's recent CI runs, newest first; null when the host can't be read. */
export function defaultBranchRuns(root) {
    return once(`runs:${root}`, () => {
        const repo = gh(root, ["repo", "view", "--json", "defaultBranchRef"]);
        const branch = repo?.defaultBranchRef?.name;
        if (!branch)
            return null;
        return gh(root, ["run", "list", "--branch", branch, "--limit", "200", "--json", "databaseId,workflowName,conclusion,createdAt,headSha"]);
    });
}
/** Recently merged pull requests with their reviews and commits; null when unreadable. */
export function mergedPullRequests(root) {
    return once(`prs:${root}`, () => gh(root, ["pr", "list", "--state", "merged", "--limit", "100", "--json", "number,mergedAt,author,reviews,commits"]));
}
/** The rules that protect the default branch, read from the host's rulesets and
 * classic branch protection (whichever the login can see); null when unreadable.
 * Rulesets are readable with read access; classic protection needs admin, so a
 * null here never means "unprotected", only "not visible from here". */
export function branchRules(root) {
    return once(`rules:${root}`, () => {
        const repo = gh(root, ["repo", "view", "--json", "defaultBranchRef"]);
        const branch = repo?.defaultBranchRef?.name;
        if (!branch)
            return null;
        const rules = gh(root, ["api", `repos/{owner}/{repo}/rules/branches/${encodeURIComponent(branch)}`]);
        let pullRequest = (rules ?? []).some((x) => x.type === "pull_request");
        let requiredChecks = (rules ?? []).flatMap((x) => (x.type === "required_status_checks" ? (x.parameters?.required_status_checks ?? []).map((c) => c.context) : []));
        if (!pullRequest && !requiredChecks.length) {
            const classic = gh(root, ["api", `repos/{owner}/{repo}/branches/${encodeURIComponent(branch)}/protection`]);
            if (!classic && !rules)
                return null;
            pullRequest = !!classic?.required_pull_request_reviews;
            requiredChecks = classic?.required_status_checks?.checks?.map((c) => c.context) ?? classic?.required_status_checks?.contexts ?? [];
        }
        return { branch, pullRequest, requiredChecks };
    });
}
/** Tag names on the host, to tell pushed releases from local-only tags; null when unreadable. */
export function hostTags(root) {
    return once(`tags:${root}`, () => gh(root, ["api", "repos/{owner}/{repo}/tags", "--paginate"])?.map((t) => t.name) ?? null);
}
