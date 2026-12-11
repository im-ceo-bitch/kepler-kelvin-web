// Only fixed fictional examples. Never accepts user-provided secrets or calls a model.
const templates={
 find:{intent:'find_record',query:'Найди доступ к рабочей почте',answer:'Подходит пример записи «Рабочая почта». Защищённое значение скрыто.',target:'mail',meta:{category:'password',purpose:'work email'}},
 save:{intent:'create_record',query:'Сохрани ключ учебного API',answer:'Подготовил черновик карточки. Подтвердите добавление вымышленного примера.',target:'api',meta:{category:'api_key',purpose:'learning API'},record:{id:'api',title:'Учебный API',kind:'Ключ доступа',description:'sandbox.example',protected:true}},
 memory:{intent:'remember',query:'Запомни день рождения друга',answer:'Подготовил пример записи памяти: 14 июня. Сохранить?',target:'birthday',meta:{category:'memory',purpose:'birthday'},record:{id:'birthday',title:'День рождения друга',kind:'Память',description:'14 июня · вымышленная дата',protected:false}},
 reminder:{intent:'create_reminder',query:'Напомни о встрече',answer:'Подготовил демонстрационное напоминание на 10:00. Оно не создаёт реального уведомления.',target:'meeting',meta:{category:'reminder',purpose:'meeting'},record:{id:'meeting',title:'Встреча',kind:'Напоминание',description:'10:00 · только демо',protected:false}},
 document:{intent:'organize_document',query:'Организуй пример документа',answer:'Подготовил карточку вымышленного документа «Учебный проект». Подтвердите добавление.',target:'document',meta:{category:'document',purpose:'learning project'},record:{id:'document',title:'Учебный проект',kind:'Документ',description:'example.pdf · файла нет',protected:true}}
};
export const scenarioIds=Object.freeze(Object.keys(templates));
const original=[{id:'mail',title:'Рабочая почта',kind:'Пароль',description:'mail.example',protected:true}];
const clone=x=>JSON.parse(JSON.stringify(x));
export function initialState(){return {records:clone(original),pending:null};}
export function choose(state,id){if(!scenarioIds.includes(id))throw new Error('Unknown fixed scenario');const t=templates[id];const existing=state.records.find(r=>r.id===t.target);return {state:{records:clone(state.records),pending:t.record&&!existing?id:null},query:t.query,answer:t.record&&existing?'Этот пример уже есть в локальном пространстве.':t.answer,intent:t.intent,metadata:clone(t.meta),result:existing?clone(existing):t.record?clone(t.record):null,needsConfirmation:!!t.record&&!existing};}
export function confirm(state){if(!state.pending||!scenarioIds.includes(state.pending))return {state,result:null};const t=templates[state.pending];if(!t.record)return {state:{...state,pending:null},result:null};const record=clone(t.record);return {state:{records:state.records.some(r=>r.id===record.id)?clone(state.records):[...clone(state.records),record],pending:null},result:record};}
export function cancel(state){return {records:clone(state.records),pending:null};}
export function previewPayload(outcome){return {intent:outcome.intent,metadata:clone(outcome.metadata)};}
