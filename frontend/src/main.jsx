import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import Compare from './Compare.jsx'
import './index.css'

const root = createRoot(document.getElementById('root'))
const render = () => root.render(location.hash === '#compare' ? <Compare /> : <App />)

addEventListener('hashchange', render)
render()
