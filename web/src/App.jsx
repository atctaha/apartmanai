import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Login from './pages/Login';
import AdminDashboard from './pages/admin/Dashboard';
import Finance from './pages/admin/Finance';
import ResidentRequests from './pages/admin/Requests';
import AdminResidents from './pages/admin/Residents';
import AdminInvoiceAI from './pages/admin/InvoiceAI';
import AdminAnnouncements from './pages/admin/Announcements';
import AdminPolls from './pages/admin/Polls';
import ResidentDashboard from './pages/resident/Dashboard';
import MyRequests from './pages/resident/MyRequests';
import ResidentAnnouncements from './pages/resident/Announcements';
import VisitorCodes from './pages/resident/VisitorCodes';
import ResidentPolls from './pages/resident/Polls';
import VerifyCode from './pages/VerifyCode';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Navigate to="/login" replace />} />
        <Route path="/login" element={<Login />} />

        {/* Public Routes */}
        <Route path="/verify/:code" element={<VerifyCode />} />

        {/* Admin Routes */}
        <Route path="/admin/dashboard" element={<AdminDashboard />} />
        <Route path="/admin/polls" element={<AdminPolls />} />
        <Route path="/admin/finance" element={<Finance />} />
        <Route path="/admin/requests" element={<ResidentRequests />} />
        <Route path="/admin/residents" element={<AdminResidents />} />
        <Route path="/admin/invoice-ai" element={<AdminInvoiceAI />} />
        <Route path="/admin/announcements" element={<AdminAnnouncements />} />

        {/* Resident Routes */}
        <Route path="/resident/dashboard" element={<ResidentDashboard />} />
        <Route path="/resident/polls" element={<ResidentPolls />} />
        <Route path="/resident/visitor-codes" element={<VisitorCodes />} />
        <Route path="/resident/all-requests" element={<MyRequests />} />
        <Route path="/resident/announcements" element={<ResidentAnnouncements />} />
      </Routes>
    </Router>
  );
}

export default App;
