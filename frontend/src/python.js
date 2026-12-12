import appCode from '../../app.py?raw'

const algorithms = import.meta.glob('../../algorithms/**/*.py', { query: '?raw', import: 'default', eager: true })
const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs'

export let loaded = false

const app = import(PYODIDE)
  .then(({ loadPyodide }) => loadPyodide())
  .then((pyodide) => {
    pyodide.FS.mkdirTree('/project/algorithms')
    pyodide.FS.writeFile('/project/app.py', appCode)
    for (const [path, code] of Object.entries(algorithms)) {
      const target = `/project/${path.slice('../../'.length)}`
      pyodide.FS.mkdirTree(target.slice(0, target.lastIndexOf('/')))
      pyodide.FS.writeFile(target, code)
    }
    pyodide.runPython("import sys; sys.path.insert(0, '/project')")
    loaded = true
    return pyodide.pyimport('app')
  })

export async function solve(request) {
  return JSON.parse((await app).run(JSON.stringify(request)))
}
