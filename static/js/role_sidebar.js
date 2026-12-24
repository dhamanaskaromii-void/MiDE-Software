document.addEventListener('DOMContentLoaded', function () {
  const sidebar = document.getElementById('roleSidebar');
  const toggle = document.getElementById('roleSidebarToggle');
  const overlay = document.getElementById('roleSidebarOverlay');
  if (!sidebar || !toggle || !overlay) return;
  function openSidebar(){ sidebar.classList.add('open'); overlay.classList.add('show'); document.body.classList.add('role-sidebar-open'); toggle.setAttribute('aria-expanded','true'); toggle.setAttribute('aria-label','Close navigation'); toggle.textContent='×'; }
  function closeSidebar(){ sidebar.classList.remove('open'); overlay.classList.remove('show'); document.body.classList.remove('role-sidebar-open'); toggle.setAttribute('aria-expanded','false'); toggle.setAttribute('aria-label','Open navigation'); toggle.textContent='☰'; }
  toggle.addEventListener('click',()=>sidebar.classList.contains('open')?closeSidebar():openSidebar());
  overlay.addEventListener('click',closeSidebar);
  document.addEventListener('keydown',e=>{if(e.key==='Escape')closeSidebar();});
  sidebar.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeSidebar));
  window.addEventListener('resize',()=>{if(window.innerWidth>992)closeSidebar();});
});
