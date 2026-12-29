document.addEventListener('DOMContentLoaded', function () {
  const menu = document.getElementById('menuToggle');
  const sidebar = document.getElementById('sidebar');
  if (menu && sidebar) menu.addEventListener('click', () => sidebar.classList.toggle('open'));

  if (window.Chart) {
    const adherenceEl = document.getElementById('weeklyAdherence');
    const adherenceCanvas = document.getElementById('adherenceChart');
    if (adherenceEl && adherenceCanvas) {
      new Chart(adherenceCanvas, {
        type: 'line',
        data: {
          labels: ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
          datasets: [{data: JSON.parse(adherenceEl.textContent), borderColor:'#2563eb', backgroundColor:'rgba(37,99,235,.10)', fill:true, tension:.35}]
        },
        options: {responsive:true, plugins:{legend:{display:false}}, scales:{y:{beginAtZero:true,max:100}}}
      });
    }
    const analyticsDataEl = document.getElementById('analyticsData');
    const analyticsCanvas = document.getElementById('analyticsChart');
    if (analyticsDataEl && analyticsCanvas) {
      const values = JSON.parse(analyticsDataEl.textContent);
      new Chart(analyticsCanvas, {
        type: 'bar',
        data: {labels:['Taken','Skipped','Missed'], datasets:[{data:[values.taken,values.skipped,values.missed], backgroundColor:['#22c55e','#f59e0b','#ef4444'], borderRadius:8}]},
        options:{plugins:{legend:{display:false}}}
      });
    }
  }

  if ('Notification' in window && Notification.permission === 'default') {
    const ask = document.createElement('button');
    ask.className = 'btn btn-light btn-sm notification-permission';
    ask.textContent = 'Enable browser reminders';
    ask.addEventListener('click', () => Notification.requestPermission());
    const topbar = document.querySelector('.topbar');
    if (topbar) topbar.insertBefore(ask, topbar.querySelector('.ms-auto'));
  }
});
