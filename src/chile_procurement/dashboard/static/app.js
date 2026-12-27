const $ = id => document.getElementById(id);
const filters = ['tipo', 'rubro', 'producto', 'region', 'comuna', 'mes', 'naturaleza', 'renovacion', 'cobro', 'composicion', 'vendedor'];
const months = ['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'];
const titles = {resumen:'Resumen del mercado', tipo:'Compradores por tipo institucional', producto:'Productos y servicios', vendedor:'Ranking de vendedores', region:'Demanda territorial', detalle:'Detalle de órdenes'};
const names = {tipo:'Tipo institucional', organismo:'Organismo', unidad:'Unidad compradora', orden:'Orden de compra', producto:'Producto', vendedor:'Vendedor', linea:'Ítems publicados', region:'Región', comuna:'Comuna'};
const format = new Intl.NumberFormat('es-CL');
const decimal = new Intl.NumberFormat('es-CL', {maximumFractionDigits:1});
const number = value => value == null ? '—' : format.format(value);
const itemNumber = new Intl.NumberFormat('es-CL', {maximumFractionDigits:6});
const itemValue = value => value == null ? '—' : itemNumber.format(Number(value));
const money = value => value == null ? 'Sin dato' : '$' + decimal.format(Number(value)/1e6) + ' M';
const percentage = (n,d) => d ? decimal.format(n/d*100)+' %' : '—';
const metric = () => $('metrica').value;
const value = r => Number(r[metric()] ?? 0);
const metricText = r => metric() === 'neto' ? money(r.neto) : number(r.ordenes);
let options, view = 'resumen', path = [], page = 0, request = 0;
function element(tag, text, cls) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
}
function fillSelect(key, rows, selected = '') {
    const select = $(key);
    select.replaceChildren(new Option('Todos', ''));
    for (const row of rows) {
        const name = row.nombre ?? 'Sin dato verificado';
        let label = key === 'producto' ? `${row.codigo} · ${name}` : name;
        if (key === 'vendedor' && row.codigo && !name.startsWith('P-')) label = `${name} · P-${row.codigo.slice(0,10)}`;
        select.add(new Option(label, row.codigo ?? '__sin_dato__'));
    }
    if ([...select.options].some(o => o.value === selected)) select.value = selected;
}
function communes() {
    const region = $('region').value;
    const selected = $('comuna').value;
    const rows = options.comuna.filter(r => !region || r.region === region);
    const unique = [...new Map(rows.map(r => [r.codigo,r])).values()];
    fillSelect('comuna', unique, selected);
}
function level() {
    if (view === 'producto') return $('producto').value ? 'linea' : 'producto';
    if (view === 'vendedor') return $('vendedor').value ? 'orden' : 'vendedor';
    if (view === 'region') return $('region').value ? 'comuna' : 'region';
    const last = path.at(-1)?.key;
    if (last === 'orden' && $('producto').value) return 'linea';
    return ({tipo:'organismo',organismo:'unidad',unidad:'orden',orden:'producto'})[last] || 'tipo';
}
function params() {
    const query = new URLSearchParams({nivel:level(), pagina:page, metrica:metric()});
    for (const key of filters) if ($(key).value) query.set(key, $(key).value);
    for (const step of path) query.set(step.key,step.code);
    if (level() === 'linea' && $('busqueda').value.trim()) query.set('busqueda', $('busqueda').value.trim());
    return query;
}
function navigate(next) {
    view = next; path = []; page = 0; $('busqueda').value = '';
    if (next === 'vendedor') $('metrica').value = 'neto';
    refresh();
}
function drill(key,row) {
    const code = row.codigo ?? '__sin_dato__';
    $('busqueda').value = '';
    if (key === 'naturaleza' || key === 'composicion') {
        $(key).value = code;
    } else if (key === 'vendedor') {
        $('vendedor').value = code; view='vendedor'; path=[];
    } else if (['producto','region','comuna'].includes(key)) {
        if (key === 'region') { $('region').value = code; communes(); }
        else $(key).value = code;
        if (!(key === 'producto' && path.at(-1)?.key === 'orden')) {
            view = key === 'producto' ? 'producto' : 'region';
            path = [];
        }
    } else {
        if (path.at(-1)?.key === key && path.at(-1)?.code === code) return;
        if (key === 'tipo') path = [];
        path.push({key, code, name:row.nombre ?? row.codigo ?? 'Sin dato'});
        view = 'detalle';
    }
    page = 0; refresh();
}
function kpis(total) {
    const cards = [
        ['Órdenes únicas',number(total.ordenes),'Actividad observada'],
        ['Entidades activas',number(total.entidades),'Organismos distintos'],
        ['Productos y servicios',number(total.productos),`${number(total.items)} ítems publicados`],
        ['Neto TI elegible',money(total.neto),`${percentage(total.ordenes_con_neto,total.ordenes)} de cobertura monetaria`],
        ['Cobertura comunal',percentage(total.ordenes_con_comuna,total.ordenes),`${number(total.ordenes_con_comuna)} órdenes con comuna`]
    ];
    $('kpis').replaceChildren(...cards.map(([label,amount,note]) => {
        const card = element('article',undefined,'card');
        card.append(element('span',label),element('strong',amount),element('small',note)); return card;
    }));
}
function monthly(rows) {
    const max = Math.max(1,...rows.map(value));
    $('chart-label').textContent = metric() === 'neto' ? 'Millones de CLP nominales · vacío cuando no existe monto elegible' : 'Órdenes únicas por mes';
    $('monthly').replaceChildren(...rows.map(row => {
        const box = element('div',undefined,'month');
        const button = element('button',undefined,'track');
        button.title = `${months[row.mes-1]}: ${metricText(row)}`;
        button.setAttribute('aria-label',button.title);
        button.style.border = '0'; button.style.padding = '0';
        button.onclick = () => { $('mes').value = String(row.mes); page = 0; refresh(); };
        const fill = element('span',undefined,'fill'); fill.style.height = `${Math.max(0,value(row)/max*100)}%`;
        button.append(fill);
        const label = metric() === 'neto' ? (row.neto == null ? '—' : decimal.format(Number(row.neto)/1e6)) : number(row.ordenes);
        box.append(element('strong',label),button,element('small',months[row.mes-1])); return box;
    }));
}
function monthlyTypes(rows) {
    const grouped = new Map();
    for (const row of rows) {
        if (!grouped.has(row.tipo_institucional)) grouped.set(row.tipo_institucional,[]);
        grouped.get(row.tipo_institucional).push(row);
    }
    const h = element('thead'), header = element('tr');
    ['Tipo institucional',...months].forEach((name,i)=>header.append(element('th',name,i?'numeric':'')));
    h.append(header);
    const body = element('tbody');
    for (const [name,values] of grouped) {
        const tr = element('tr'); tr.append(element('td',name));
        for (const row of values) {
            const cell = element('td',metricText(row),'numeric');
            cell.title = `${number(row.ordenes)} órdenes · ${number(row.entidades)} entidades · cobertura monetaria ${percentage(row.ordenes_con_neto,row.ordenes)}`;
            tr.append(cell);
        }
        body.append(tr);
    }
    $('monthly-types').replaceChildren(h,body);
}
function bars(id, rows, key) {
    const max = Math.max(1,...rows.map(value));
    $(id).replaceChildren(...rows.map(row => {
        const item = element('div',undefined,'bar-item');
        const label = row.nombre ?? row.codigo ?? 'Sin dato verificado';
        const name = key ? element('button',label) : element('span',label);
        name.title = label;
        if (key) {
            name.onclick = () => drill(key,row);
            item.classList.add('drillable');
            item.onclick = event => { if (event.target !== name) drill(key,row); };
        }
        const track = element('div',undefined,'bar'); const bar = element('span');
        bar.style.width = `${Math.max(0,value(row)/max*100)}%`; track.append(bar);
        item.append(name,element('strong',metricText(row)),track); return item;
    }));
    if (!rows.length) $(id).append(element('p','Sin compras en la selección.','muted'));
}
function compositionSummary(data) {
    bars('composition-bars',data.composiciones,'composicion');
    const compoundAmount = data.total.items_compuestos ? data.total.neto_compuesto : 0;
    const reviewAmount = data.total.items_revision ? data.total.neto_revision : 0;
    $('composition-total').textContent = `${number(data.total.items_compuestos)} compuestos · ${money(compoundAmount)} | ${number(data.total.items_revision)} por revisar · ${money(reviewAmount)}`;
}
function natureSummary(data) {
    bars('nature-bars',data.naturalezas,'naturaleza');
    const identified = data.naturalezas.filter(r => !['Mixta o ambigua','Sin evidencia suficiente'].includes(r.codigo)).reduce((sum,r)=>sum+r.items,0);
    $('nature-coverage').textContent = `${percentage(identified,data.total.items)} de ítems con categoría inferida`;
    const renewals = data.renovaciones.find(r=>r.codigo==='Renovación explícita');
    $('renewal-note').textContent = `${number(renewals?.items ?? 0)} ítems con renovación explícita. Los conteos de órdenes pueden solaparse entre categorías.`;
}
function breadcrumbs() {
    const fromVendor = path[0]?.key === 'orden' && $('vendedor').value;
    const fromProduct = path[0]?.key === 'orden' && $('producto').value;
    const home = element('button',fromVendor ? 'Vendedores' : fromProduct ? 'Productos y servicios' : 'Tipos de entidad');
    home.onclick = () => { if (fromVendor) view='vendedor'; else if (fromProduct) view='producto'; path=[]; page=0; $('busqueda').value=''; refresh(); };
    $('breadcrumbs').replaceChildren(home,...path.map((step,i) => {
        const button = element('button',step.name);
        button.onclick = () => {path=path.slice(0,i+1);page=0;$('busqueda').value='';refresh();}; return button;
    }));
    $('breadcrumbs').hidden = view !== 'detalle';
}
function specification(text) {
    const cell = element('td',undefined,'specification');
    if (!text) cell.textContent = 'Sin especificación';
    else if (text.length <= 220) cell.textContent = text;
    else {
        const details = element('details');
        details.append(element('summary',text.slice(0,200)+'…'),element('div',text));
        cell.append(details);
    }
    return cell;
}
function itemTable(data) {
    const headings = ['Orden / ítem', 'Producto / comprador', 'Vendedor', 'Naturaleza inferida', 'Composición', 'Especificación del comprador', 'Especificación del proveedor', 'Cantidad publicada / unidad', 'Precio unitario publicado', 'Neto publicado', 'Neto elegible CLP'];
    const head = element('tr');
    headings.forEach((name,i) => head.append(element('th',name,i>=7?'numeric':'')));
    $('thead').replaceChildren(head);
    $('tbody').replaceChildren(...data.detalle.map(row => {
        const tr = element('tr');
        const order = element('td');
        if (path.at(-1)?.key === 'orden' && path.at(-1)?.code === row.orden) order.append(element('span',row.orden));
        else {
            const button = element('button',row.orden);
            button.onclick = () => drill('orden',{codigo:row.orden,nombre:row.orden});
            order.append(button);
        }
        order.append(element('small',`${row.fecha_envio} · Ítem ${row.item}`,'item-meta'));
        const product = element('td',row.producto_nombre);
        product.append(element('small',`${row.producto} · ${row.organismo_nombre ?? 'Sin organismo'}`,'item-meta'));
        const currency = row.moneda ?? 'Moneda sin dato';
        const amount = value => value == null ? '—' : `${itemValue(value)} ${currency}`;
        const quantity = element('td',`${itemValue(row.cantidad)} ${row.unidad_medida ?? ''}`,'numeric');
        if (row.unidad_medida?.trim().toLowerCase() === 'global') {
            quantity.append(element('small','Unidad global · revisar especificación para conocer unidades físicas','item-meta'));
        }
        const vendor = element('td',row.vendedor_nombre);
        vendor.append(element('small',row.evidencia_vendedor,'item-meta'));
        if (row.fuente_vendedor?.startsWith('https://')) {
            const source=element('a','Consultar evidencia','item-meta'); source.href=row.fuente_vendedor; source.target='_blank'; source.rel='noopener noreferrer'; vendor.append(source);
        }
        const composition = element('td',row.composicion);
        if (row.familias_mencionadas?.length) composition.append(element('small',row.familias_mencionadas.join(', '),'item-meta'));
        if (row.composicion !== 'Sin señal de composición') composition.append(element('small',row.evidencia_composicion,'item-meta'));
        if (row.composicion === 'Compuesto detectado') composition.append(element('small','Monto del conjunto','item-meta'));
        const nature = element('td',row.naturaleza);
        nature.append(element('small',row.evidencia_naturaleza,'item-meta'));
        if (row.evidencia_naturaleza?.startsWith('Título de OC') && row.nombre_orden) {
            nature.append(element('small',row.nombre_orden,'item-meta'));
        }
        if (row.evidencia_naturaleza?.includes('licitación vinculada')) {
            nature.append(element('small',`${row.licitacion ?? ''} · ${row.nombre_licitacion ?? ''}`,'item-meta'));
        }
        if (row.renovacion === 'Renovación explícita') nature.append(element('small',row.renovacion,'item-meta'));
        if (row.concepto_cobro && row.concepto_cobro !== 'Sin evidencia suficiente') {
            nature.append(element('small',`Cobro: ${row.concepto_cobro}`,'item-meta'));
        }
        tr.append(order,product,vendor,nature,composition,specification(row.especificacion_comprador),specification(row.especificacion_proveedor),
            quantity,
            element('td',amount(row.precio_unitario),'numeric'),element('td',amount(row.neto_publicado),'numeric'),
            element('td',row.neto_elegible == null ? 'Sin dato' : `$${itemValue(row.neto_elegible)}`,'numeric'));
        return tr;
    }));
}
function table(data) {
    const key = level();
    const isItem = key === 'linea';
    $('table-title').textContent = isItem ? `Ítems publicados · ${$('producto').selectedOptions[0]?.textContent ?? ''}` : names[key];
    $('item-search').hidden = !isItem;
    $('thead').closest('table').classList.toggle('item-table',isItem);
    $('hint').textContent = isItem ? 'Consulta la descripción original de cada ítem y abre su orden. Los importes publicados conservan su moneda original.' : ['tipo','organismo','unidad','orden','producto','vendedor'].includes(key) ? 'Selecciona una fila o haz doble clic para abrir su detalle.' : 'Los conteos se recalculan para cada grupo. El mismo organismo u orden puede figurar en varios grupos.';
    breadcrumbs();
    if (isItem) itemTable(data);
    else {
    const isVendor = key === 'vendedor';
    const isProduct = key === 'producto';
    const headings = isVendor ? [names[key], 'Órdenes', 'Compradores', 'Productos', 'Neto TI (CLP)', 'Neto de compuestos', 'Cobertura neto']
        : isProduct ? [names[key], 'Órdenes', 'Entidades', 'Neto TI (CLP)', 'Neto de compuestos', 'Ítems compuestos', 'Cobertura neto']
        : [names[key], 'Órdenes', 'Entidades', 'Neto TI (CLP)', 'Cobertura neto', 'Cobertura comuna'];
    const head = element('tr'); headings.forEach((h,i) => head.append(element('th',h,i?'numeric':''))); $('thead').replaceChildren(head);
    $('tbody').replaceChildren(...data.detalle.map(row => {
        const tr = element('tr'); const cell = element('td');
        const label = row.nombre ?? row.codigo ?? 'Sin dato verificado';
        const btn = element('button',label); btn.title = row.codigo ?? label;
        btn.onclick = () => drill(key,row); cell.append(btn);
        if (isVendor && row.evidencia_vendedor) cell.append(element('small',`${row.evidencia_vendedor}${row.codigo ? ' · P-'+row.codigo.slice(0,10) : ''}`,'item-meta'));
        if (isVendor && row.fuente_vendedor?.startsWith('https://')) {
            const source = element('a','Consultar evidencia','item-meta'); source.href=row.fuente_vendedor; source.target='_blank'; source.rel='noopener noreferrer'; cell.append(source);
        }
        if (key === 'producto') {
            tr.classList.add('drillable');
            tr.onclick = e => {if(e.target !== btn) drill(key,row);};
        } else tr.ondblclick = e => {if(e.target !== btn) drill(key,row);};
        const compound = money(row.items_compuestos ? row.neto_compuesto : 0);
        const values = isVendor ? [number(row.ordenes),number(row.entidades),number(row.productos),money(row.neto),compound,percentage(row.ordenes_con_neto,row.ordenes)]
            : isProduct ? [number(row.ordenes),number(row.entidades),money(row.neto),compound,number(row.items_compuestos),percentage(row.ordenes_con_neto,row.ordenes)]
            : [number(row.ordenes),number(row.entidades),money(row.neto),percentage(row.ordenes_con_neto,row.ordenes),percentage(row.ordenes_con_comuna,row.ordenes)];
        tr.append(cell,...values.map(v=>element('td',v,'numeric')));
        return tr;
    }));
    }
    if (!data.detalle.length) {const tr = element('tr');const td=element('td','Sin compras para los filtros seleccionados.');td.colSpan=isItem?11:(['vendedor','producto'].includes(key)?7:6);tr.append(td);$('tbody').append(tr);}
    $('pages').textContent = data.cantidad ? `${page*50+1}–${Math.min((page+1)*50,data.cantidad)} de ${number(data.cantidad)}` : '0 resultados';
    $('prev').disabled = page===0; $('next').disabled = (page+1)*50>=data.cantidad;
    $('classification').replaceChildren();
    for(const row of data.clasificacion ?? []) {
        const p = element('p',`${row.organismo_nombre} · ${row.evidencia_tipo} · ${row.vigencia_tipo} · Sector: ${row.sector_publicado ?? 'Sin sector'}. `,'muted');
        if (row.fuente_tipo?.startsWith('https://')) {
            const a = element('a','Consultar fuente institucional'); a.href=row.fuente_tipo; a.target='_blank'; a.rel='noopener noreferrer'; p.append(a);
        }
        $('classification').append(p);
    }
    $('lines').replaceChildren();
    if (!isItem && data.lineas?.length) {
        const first = data.lineas[0];
        $('lines').append(element('h3',`Productos de la orden ${first.orden}`),element('p',`${first.fecha_envio} · ${first.organismo_nombre} · ${first.unidad_nombre ?? 'Unidad sin dato'} · ${first.region_nombre ?? ''} · ${first.comuna ?? 'Sin comuna verificada'} · ${first.canal} · ${first.evidencia_comuna}`,'muted'));
        const t=element('table');const h=element('tr'); ['Código','Producto','Rubro','Neto elegible'].forEach(x=>h.append(element('th',x)));const th=element('thead');th.append(h);t.append(th);
        const b = element('tbody');
        for (const r of data.lineas) {
            const tr = element('tr');
            const product = element('td');
            const button = element('button',r.producto_nombre);
            button.onclick = () => drill('producto',{codigo:r.producto,nombre:r.producto_nombre});
            product.append(button);
            tr.append(element('td',r.producto),product,element('td',r.rubro),element('td',money(r.neto)));
            b.append(tr);
        }
        t.append(b); $('lines').append(t);
    }
}
async function load(url) {
    const response = await fetch(url); const data = await response.json();
    if (!response.ok) throw new Error(data.error ?? 'Error de consulta'); return data;
}
async function refresh() {
    const id = ++request; $('status').textContent = 'Consultando datos…';
    try {
        const data = await load('/api/demanda?'+params()); if (id !== request) return;
        kpis(data.total); compositionSummary(data); natureSummary(data); monthly(data.mensual); monthlyTypes(data.mensual_tipo); bars('types',data.tipos,'tipo'); bars('products',data.productos,'producto'); bars('vendors',data.vendedores,'vendedor'); bars('regions',data.territorio,'region'); bars('evidence',data.evidencia,null); table(data);
        $('overview').hidden = view !== 'resumen'; $('view-title').textContent = titles[view];
        $('metrica').options[0].textContent = level() === 'linea' ? 'Fecha de envío' : 'Órdenes';
        document.querySelectorAll('nav button').forEach(btn=>btn.classList.toggle('active',btn.dataset.view===view));
        $('status').textContent = data.total.ordenes && data.total.ordenes_con_neto / data.total.ordenes < .9 ? 'Cobertura monetaria inferior al 90 % en este corte.' : '';
    } catch(error) { if (id === request) $('status').textContent = error.message; }
}
async function init() {
    try {
        options = await load('/api/opciones');
        for (const key of filters.filter(k=>k!=='mes'&&k!=='comuna')) fillSelect(key,options[key]);
        communes(); fillSelect('mes',months.map((nombre,i)=>({nombre,codigo:i+1})));
        for (const key of filters) $(key).onchange=()=>{if(key==='region') communes();path=[];page=0;$('busqueda').value='';refresh();};
        $('metrica').onchange=()=>{page=0;refresh();};
        $('item-search').onsubmit=event=>{event.preventDefault();page=0;refresh();};
        $('clear-search').onclick=()=>{$('busqueda').value='';page=0;refresh();};
        $('reset').onclick=()=>{for(const key of filters) $(key).value='';communes();path=[];page=0;$('busqueda').value='';refresh();};
        $('prev').onclick=()=>{page=Math.max(0,page-1);refresh();}; $('next').onclick=()=>{page++;refresh();};
        document.querySelectorAll('nav button').forEach(btn=>btn.onclick=()=>navigate(btn.dataset.view));
        refresh();
    } catch(error) {$('status').textContent=error.message;}
}
init();
