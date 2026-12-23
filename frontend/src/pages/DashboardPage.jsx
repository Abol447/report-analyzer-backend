import Sidebar from '../components/layout/Sidebar';
import DashboardHeader from '../components/dashboard/DashboardHeader';
import StatsGrid from '../components/dashboard/StatsGrid';
import UploadCard from '../components/reports/UploadCard';
import DocumentList from '../components/reports/DocumentList';
import CourseTable from '../components/reports/CourseTable';
import Notice from '../components/ui/Notice';
import useReports from '../hooks/useReports';
import { useState } from 'react';
import DeleteDialog from '../components/reports/DeleteDialog';
import CareerSection from '../components/career/CareerSection';
import InterestSection from '../components/assessments/InterestSection';

export default function DashboardPage() {
  const reports = useReports();
  const [deleting, setDeleting] = useState(null);
  const locked = reports.busy || Boolean(reports.pending);
  return <div className="dashboard-shell">
    <Sidebar />
    <main className="dashboard-main">
      <DashboardHeader />
      <StatsGrid rows={reports.rows} />
      <Notice>{reports.error}</Notice>
      <Notice success>{reports.message}</Notice>
      <div className="workspace-grid"><UploadCard onUpload={reports.upload} busy={reports.busy} disabled={locked} />
        <DocumentList documents={reports.documents} selected={reports.selected} onOpen={reports.open}
          onDelete={setDeleting} busy={locked} loading={reports.loadingList} />
      </div>
      <CourseTable rows={reports.rows} selected={reports.selected} busy={reports.busy}
        pending={reports.pending} onEdit={reports.editRow} onRemove={reports.removeRow} onConfirm={reports.confirm} />
      <CareerSection />
      <InterestSection />
      <footer className="dashboard-footer"><span>کارنامه‌یار</span> قدم‌های کوچک، مسیرهای روشن.</footer>
    </main>
    {deleting && <DeleteDialog document={deleting} onCancel={() => setDeleting(null)}
      onConfirm={() => { const document = deleting; setDeleting(null); reports.remove(document); }} />}
  </div>;
}
