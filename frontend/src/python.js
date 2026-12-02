import app from '../../app.py?raw'

const algorithms = import.meta.glob('../../algorithms/*.py', { query: '?raw', import: 'default', eager: true })

export let pythonReady = false

const ready = Promise.resolve().then(() => loadPyodide()).then((pyodide) => {
  pyodide.FS.mkdirTree('/project/algorithms')
  pyodide.FS.writeFile('/project/app.py', app)
  for (const [path, code] of Object.entries(algorithms)) {
    pyodide.FS.writeFile(`/project/algorithms/${path.split('/').pop()}`, code)
  }
  pyodide.runPython("import sys; sys.path.insert(0, '/project')")
  pythonReady = true
  return pyodide.pyimport('app')
})

export async function solveInPython(request) {
  const app = await ready
  return JSON.parse(app.run(JSON.stringify(request)))
}
