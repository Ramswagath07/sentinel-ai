import { useState } from 'react';
import TopBar, { LOCATIONS } from './components/TopBar';
import Sidebar from './components/Sidebar';
import CommandCenter from './pages/CommandCenter';
import DataHealth from './pages/DataHealth';
import type { Location } from './types/api';
import api from './services/api';

export default function App() {
  const [location, setLocation] = useState<Location>(LOCATIONS[0]); // Chennai default
  const [page, setPage] = useState('command');
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      await api.refreshEarthquakes('day');
      setLastUpdated(new Date());
      // Force child pages to re-fetch by remounting via key change on location object
      setLocation((loc) => ({ ...loc }));
    } finally {
      setRefreshing(false);
    }
  };

  return (
    <div className="h-screen flex flex-col">
      <TopBar
        location={location}
        onLocationChange={setLocation}
        onRefresh={handleRefresh}
        refreshing={refreshing}
        lastUpdated={lastUpdated}
      />
      <div className="flex flex-1 min-h-0">
        <Sidebar active={page} onSelect={setPage} />
        <main className="flex-1 min-w-0 overflow-y-auto">
          {page === 'command' && <CommandCenter location={location} />}
          {page === 'health' && <DataHealth />}
        </main>
      </div>
    </div>
  );
}
