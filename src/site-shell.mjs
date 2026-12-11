// Shared static site chrome. No account, analytics or network logic.
const groups=[
 ['Продукты', [['Kelvin для iPhone','/#download'],['Kelvin.passwords','/#vault'],['Kelvin ID','/account.html'],['Playground','/playground.html'],['Демо','/#demo'],['Инструменты','/tools.html']]],
 ['Безопасность',[['Trust Center','/trust.html'],['Security Center','/security-center.html'],['Защита данных','/security.html'],['Уязвимости','/disclosure.html']]],
 ['Данные',[['Конфиденциальность','/privacy.html'],['Локальное хранение','/privacy.html#local-data'],['Данные и ИИ','/privacy.html#local-data'],['Удаление данных','/privacy.html#data-requests'],['Данные сайта','/privacy.html#site-data'],['Условия использования','/privacy.html#terms']]],
 ['Поддержка',[['Вопросы и помощь','/#faq'],['Статус системы','/status.html'],['Лицензии открытого ПО','/forma-license.txt']]]
];
const mainLinks=[['Kelvin','/'],['Kelvin.passwords','/#vault'],['Playground','/playground.html'],['Безопасность','/security.html'],['Поддержка','/#faq']];
const desktopLinks=[['Playground','/playground.html'],['Инструменты','/tools.html'],['Trust Center','/trust.html'],['Kelvin ID','/account.html'],['Status','/status.html']];
export function siteShell(html, {logo,home=false}={}){
 const href=url=>home&&url.startsWith('/#')?url.slice(1):url;
 const link=([label,url])=>`<a href="${href(url)}">${label}</a>`;
 const brand=`<a class="brand site-brand" aria-label="Kelvin — главная" href="${home?'#home':'/'}"><img alt="Kelvin" width="108" height="30" src="${logo}"></a>`;
 const cta=`<a class="site-cta" href="/playground.html">Попробовать Kelvin</a>`;
 const header=`<header class="nav site-nav">${brand}<nav class="site-desktop" aria-label="Основная навигация">${desktopLinks.map(link).join('')}${cta}</nav><details class="site-mobile"><summary class="menu" aria-label="Меню"><span class="site-menu-icon" aria-hidden="true"><i></i><i></i></span></summary><nav id="drawer" class="site-menu-panel" aria-label="Мобильная навигация">${mainLinks.map(link).join('')}${cta}</nav></details></header>`;
 const footer=`<footer class="footer site-footer"><div class="shell site-footer-inner"><div class="site-footer-intro">${brand.replace("brand site-brand","site-brand")}<p class="site-footer-tagline">Private Intelligence.</p><p class="site-footer-caption">Личное остаётся личным.</p></div><nav class="site-footer-grid" aria-label="Разделы сайта">${groups.map(([title,links])=>`<section><h2>${title}</h2>${links.map(link).join('')}</section>`).join('')}</nav><div class="site-footer-data"><h2>О ваших данных</h2><p>Публичное демо не подключается к реальному сейфу или ChatGPT. Возможности Kelvin ID зависят от доступности серверного адаптера. <a href="/privacy.html">Как обрабатываются данные ↗</a></p></div><div class="site-footer-bottom"><span class="site-footer-locale">◎ Русский</span><span>© 2026 Kelvin</span><span>Kelvin Web 1.6</span></div><p class="site-footer-legal">Документация не является независимым аудитом или полной юридической политикой. <a href="/forma-license.txt">Forma · MIT</a></p></div></footer>`;
 if(!html.includes('<!--__SITE_HEADER__-->')||!html.includes('<!--__SITE_FOOTER__-->'))throw new Error('Missing shared chrome placeholders');
 return html.replace('<!--__SITE_HEADER__-->',()=>header).replace('<!--__SITE_FOOTER__-->',()=>footer);
}
