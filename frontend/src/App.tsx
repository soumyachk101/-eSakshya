import { BrowserRouter, Routes, Route } from 'react-router-dom'
import ReceiverCheck from './pages/ReceiverCheck'
import AnalystNetwork from './pages/AnalystNetwork'
import EvidenceStudio from './pages/EvidenceStudio'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<ReceiverCheck />} />
        <Route path="/network" element={<AnalystNetwork />} />
        <Route path="/evidence" element={<EvidenceStudio />} />
      </Routes>
    </BrowserRouter>
  )
}
