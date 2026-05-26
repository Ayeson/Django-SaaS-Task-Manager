// Scroll-reveal
const io = new IntersectionObserver((entries)=>{entries.forEach(e=>{if(e.isIntersecting) e.target.classList.add('visible');});},{threshold:.12});
document.querySelectorAll('.fade-in').forEach(el=>io.observe(el));
