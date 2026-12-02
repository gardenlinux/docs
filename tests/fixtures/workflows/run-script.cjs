// Mock GitHub responses and capture calls; this does not validate GitHub's API schemas.
const fs = require('node:fs');
const {spawnSync} = require('node:child_process');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const outputs = {};
const calls = [];
const core = {
  setOutput: (name, value) => { outputs[name] = value; },
  setFailed: message => { throw new Error(message); },
  info: () => {},
};
const exec = {getExecOutput: async (command, args) => {
  const result = spawnSync(command, args, {encoding: 'utf8'});
  if (result.error) throw result.error;
  return {exitCode: result.status, stdout: result.stdout};
}};
const github = {
  paginate: async () => input.files || [],
  rest: {
    pulls: {
      get: async () => ({data: input.source}),
      listFiles: () => {},
      list: async () => ({data: input.prs || []}),
      update: async args => { calls.push({method: 'update', args}); },
      create: async args => {
        calls.push({method: 'create', args});
        return {data: {number: 42, html_url: 'https://example.test/pull/42'}};
      },
    },
  },
  graphql: async (query, args) => { calls.push({method: 'graphql', query, args}); },
};
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
(async () => {
  const script = new AsyncFunction('context', 'core', 'exec', 'github', 'require', input.script);
  await script(input.context || {}, core, exec, github, require);
  console.log(JSON.stringify({outputs, calls}));
})().catch(error => { console.error(error.message); process.exitCode = 1; });
