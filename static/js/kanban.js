// Minimal drag-and-drop Kanban
function csrf(){const m=document.cookie.match(/csrftoken=([^;]+)/);return m?m[1]:''}
document.querySelectorAll('.task').forEach(t=>{
  t.addEventListener('dragstart',e=>{e.dataTransfer.setData('id',t.dataset.id);});
});
document.querySelectorAll('.col-kanban').forEach(col=>{
  col.addEventListener('dragover',e=>e.preventDefault());
  col.addEventListener('drop',async e=>{
    e.preventDefault();
    const id=e.dataTransfer.getData('id');
    const status=col.dataset.status;
    const card=document.querySelector(`.task[data-id="${id}"]`);
    if(card) col.appendChild(card);
    await fetch(`/tasks/${id}/move/`,{method:'POST',headers:{'X-CSRFToken':csrf(),'Content-Type':'application/x-www-form-urlencoded'},body:`status=${status}`});
  });
});
