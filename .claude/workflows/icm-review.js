export const meta = {
  name: 'icm-review',
  description: 'ICM review: one read-only reviewer per changed file against the project rules, each finding checked by an independent refuter, one ranked list',
  phases: ['Scope', 'Review', 'Refute'],
}

const base = (args && args.base) || 'the default branch'
const RO = 'Read-only: never create, edit or delete a file, never change the ICM stage. '

phase('Scope')
const scope = await agent(
  RO + `List the files changed between ${base} and the working tree (git diff --name-only, plus untracked files git status shows). ` +
  'Leave out files under .ai_workspace/.generated/, .claude/ and lock files.',
  { label: 'changed files', schema: { type: 'object', required: ['files'], properties: { files: { type: 'array', items: { type: 'string' } } } } },
)
const files = (scope && scope.files) || []
log(`${files.length} changed file(s)`)

const FINDINGS = {
  type: 'object', required: ['findings'],
  properties: { findings: { type: 'array', items: {
    type: 'object', required: ['file', 'line', 'problem', 'why', 'how_to_show'],
    properties: { file: { type: 'string' }, line: { type: 'integer' }, problem: { type: 'string' }, why: { type: 'string' }, how_to_show: { type: 'string' } },
  } } },
}

phase('Review')
const reviews = await pipeline(files, f => agent(
  RO + `Review ${f}. First read CLAUDE.md and every .claude/rules/ file whose paths: match ${f}. ` +
  'Report only problems you would block a merge for, each with file, line, the problem, why it matters and how to show it fails. ' +
  'No style notes unless a rule demands them. An empty list is a valid answer.',
  { label: f, schema: FINDINGS },
))
const all = reviews.filter(Boolean).flatMap(r => r.findings || [])

phase('Refute')
const checked = await pipeline(all, x => agent(
  RO + `Try to refute this review finding. Read the code yourself; do not trust the finding. ` +
  `File ${x.file}, line ${x.line}: ${x.problem} (claimed because: ${x.why}). ` +
  'Answer confirmed only with your own file:line evidence; refuted when the code shows it is wrong; unverified when you cannot tell.',
  { label: `${x.file}:${x.line}`, schema: { type: 'object', required: ['verdict', 'evidence'],
    properties: { verdict: { type: 'string', enum: ['confirmed', 'refuted', 'unverified'] }, evidence: { type: 'string' } } } },
))

const rank = { confirmed: 0, unverified: 1 }
return all
  .map((x, i) => ({ ...x, verdict: checked[i] ? checked[i].verdict : 'unverified', evidence: checked[i] ? checked[i].evidence : '' }))
  .filter(x => x.verdict !== 'refuted')
  .sort((a, b) => rank[a.verdict] - rank[b.verdict])
