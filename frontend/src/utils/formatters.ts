// Date formatting utilities

export const formatLocalTime = (timestamp: string): string => {
  const date = new Date(timestamp + 'Z'); // Add 'Z' to ensure UTC parsing
  return date.toLocaleString(undefined, {
    timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true
  });
};

export const formatLocalTimeShort = (timestamp: string): string => {
  const date = new Date(timestamp + 'Z'); // Add 'Z' to ensure UTC parsing
  return date.toLocaleTimeString(undefined, {
    timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true
  });
};

export const formatLocalDate = (timestamp: string): string => {
  const date = new Date(timestamp + 'Z'); // Add 'Z' to ensure UTC parsing
  return date.toLocaleDateString(undefined, {
    timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  });
};

export const formatRelativeTime = (timestamp: string): string => {
  const date = new Date(timestamp + 'Z'); // Add 'Z' to ensure UTC parsing
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  
  if (diffMins < 1) return 'Just now';
  if (diffMins < 60) return `${diffMins} minutes ago`;
  if (diffMins < 1440) return `${Math.floor(diffMins / 60)} hours ago`;
  return `${Math.floor(diffMins / 1440)} days ago`;
};
