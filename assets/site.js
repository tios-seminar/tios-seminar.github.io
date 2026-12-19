
function show(){
 const page=['past','contact'].includes(location.hash.slice(1))?location.hash.slice(1):'home'
 for(const part of document.querySelectorAll('main > section')) part.hidden=part.id!==page
 for(const a of document.querySelectorAll('nav a')){
 if(a.hash==='#'+page){a.setAttribute('aria-current','page');document.title=page==='home'?'TIOS — Theoretical Industrial Organization Seminar':a.textContent+' — TIOS'}
 else a.removeAttribute('aria-current')
 }
 window.scrollTo(0,0)
}
window.addEventListener('hashchange',show);show()
