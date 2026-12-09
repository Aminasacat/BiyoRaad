/* Page logic. Each key matches <body data-page="...">. */
const C={blue:'#0a5c99',teal:'#0fb5ae',aqua:'#7fd8d4',amber:'#f2a93b',red:'#d9534f',grey:'#9fb3c8'};
const mk=(id,cfg)=>{const e=document.getElementById(id);if(e&&window.Chart){Chart.defaults.font.family="'Plus Jakarta Sans',sans-serif";return new Chart(e,cfg)}};
const qs=k=>new URLSearchParams(location.search).get(k);
const osm=(id,c,z)=>{const m=L.map(id).setView(c,z);L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'&copy; OpenStreetMap contributors',maxZoom:18}).addTo(m);return m};
const pin=s=>L.divIcon({className:'',html:`<span class="pin ${s}"><i class="bi bi-droplet-fill"></i></span>`,iconSize:[34,34],iconAnchor:[17,34],popupAnchor:[0,-30]});
const srcName=id=>(getSources().find(s=>s.id==id)||{name:'-'}).name;
const empty=(message=t('none'))=>`<div class="text-center text-muted py-5 w-100"><i class="bi bi-droplet display-4"></i><p class="mt-2 mb-0">${escapeHtml(message)}</p></div>`;
const reportTypeLabel=type=>t(type==='water_shortage'?'report_type_shortage':type==='broken_water_point'?'report_type_broken':'report_type_other');
const reportLocation=report=>[report.town_name,report.district_name,report.region_name].filter(Boolean).map(escapeHtml).join(', ');
const updateChart=(id,config)=>{
  if(!window.Chart)return;
  const chart=Chart.getChart(id);
  if(chart){
    chart.data=config.data;
    chart.update();
  }else{
    mk(id,config);
  }
};
const updateDashboardCharts=(summary,ids,typeChart)=>{
  const sourceTypes=summary.source_types;
  const typeNames={well:'source_well',borehole:'source_borehole',spring:'source_spring'};
  updateChart(ids.types,{
    type:typeChart,
    data:{
      labels:sourceTypes.map(item=>t(typeNames[item.type]||'type')),
      datasets:[{
        data:sourceTypes.map(item=>item.count),
        backgroundColor:[C.blue,C.teal,C.aqua],
        borderRadius:6,
        borderWidth:0,
      }],
    },
    options:typeChart==='bar'
      ?{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true,ticks:{precision:0}}}}
      :{responsive:true,maintainAspectRatio:false,cutout:'62%',plugins:{legend:{position:'bottom'}}},
  });
  const availabilityColors={
    available:C.teal,
    low:C.amber,
    empty:C.red,
    under_maintenance:C.grey,
  };
  updateChart(ids.availability,{
    type:'doughnut',
    data:{
      labels:summary.source_availability.map(item=>t(`s_${item.status}`)),
      datasets:[{
        data:summary.source_availability.map(item=>item.count),
        backgroundColor:summary.source_availability.map(item=>availabilityColors[item.status]),
        borderWidth:0,
      }],
    },
    options:{responsive:true,maintainAspectRatio:false,cutout:'68%',plugins:{legend:{position:'bottom'}}},
  });
  const reportColors={
    pending:C.amber,
    under_review:C.blue,
    resolved:C.teal,
    rejected:C.red,
  };
  updateChart(ids.reports,{
    type:'doughnut',
    data:{
      labels:summary.report_status.map(item=>t(`r_${item.status}`)),
      datasets:[{
        data:summary.report_status.map(item=>item.count),
        backgroundColor:summary.report_status.map(item=>reportColors[item.status]),
        borderWidth:0,
      }],
    },
    options:{responsive:true,maintainAspectRatio:false,cutout:'68%',plugins:{legend:{position:'bottom'}}},
  });
};
const apiSourceCard=s=>`<div class="col-md-6 col-xl-4"><div class="card br-card h-100"><div class="card-body">
 <div class="d-flex justify-content-between align-items-center mb-2"><span class="type-pill"><i class="bi ${TYPE_ICON[s.source_type_display]||'bi-droplet'}"></i> ${escapeHtml(s.source_type_display)}</span>${badge(s.availability_status)}</div>
 <h5>${escapeHtml(s.name)}</h5><p class="text-muted small mb-2"><i class="bi bi-geo-alt"></i> ${escapeHtml(s.town_name)}, ${escapeHtml(s.district_name)}, ${escapeHtml(s.region_name)}</p>
 <p class="text-muted small mb-0">${escapeHtml(s.description||t('no_description'))}</p></div>
 <div class="card-footer bg-transparent border-0 pb-3"><a class="btn btn-outline-teal btn-sm w-100" href="source-details.html?id=${encodeURIComponent(s.id)}">${t('details')}</a></div></div></div>`;
const repRow=(r,admin)=>`<tr><td>${fmtDate(r.date)}</td><td>${srcName(r.sourceId)}</td><td>${r.type}</td><td><span class="sev sev-${r.severity}">${t('sev_'+r.severity)}</span></td><td>${rbadge(r.status)}</td></tr>`;
const FORMS={};

const apiErrorMessage=data=>{
  if(data&&typeof data.detail==='string')return data.detail;
  const errors=[];
  Object.keys(data||{}).forEach(key=>{
    const values=Array.isArray(data[key])?data[key]:[data[key]];
    values.forEach(value=>errors.push(`${key}: ${value}`));
  });
  return errors.join(' ')||t('api_error');
};
const waterApi=async(url,options={})=>{
  const headers={Accept:'application/json',...(options.headers||{})};
  const method=(options.method||'GET').toUpperCase();
  if(method!=='GET'){
    headers['X-CSRFToken']=csrfToken();
    if(options.body)headers['Content-Type']='application/json';
  }
  const response=await fetch(url,{credentials:'same-origin',...options,headers});
  if(response.status===204)return null;
  let data;
  try{data=await response.json()}catch(error){
    const apiError=new Error(t('api_error'));
    apiError.status=response.status;
    throw apiError;
  }
  if(!response.ok){
    const apiError=new Error(apiErrorMessage(data));
    apiError.status=response.status;
    throw apiError;
  }
  return data;
};
const showNotice=(element,message,className='text-muted')=>{
  element.replaceChildren();
  const notice=document.createElement('p');
  notice.className=className;
  notice.textContent=message;
  element.appendChild(notice);
};

const PAGES={
async home(){
  try{
    const sources=await waterApi('/api/water-sources/');
    const regions=new Set(sources.map(source=>source.region));
    $('#cSources').textContent=sources.length.toLocaleString();
    $('#cRegions').textContent=regions.size.toLocaleString();
    $('#cAvailable').textContent=sources.filter(source=>source.availability_status==='available').length.toLocaleString();
    $('#cTypes').textContent=new Set(sources.map(source=>source.source_type)).size.toLocaleString();
    const live=sources.slice(0,4);
    $('#liveList').innerHTML=live.map(source=>`<div class="row-s"><span>${escapeHtml(source.town_name)}</span>${badge(source.availability_status)}</div>`).join('')||empty(t('api_empty'));
    const available=sources.filter(source=>source.availability_status==='available').slice(0,3);
    $('#featured').innerHTML=available.length?available.map(apiSourceCard).join(''):empty(sources.length?t('no_available_sources'):t('api_empty'));
  }catch(error){
    showNotice($('#featured'),t('api_load_error'),'text-danger text-center py-4 w-100');
    showNotice($('#liveList'),t('api_load_error'),'text-danger text-center');
  }
},
register(){
  $('#rPass2').addEventListener('input',e=>e.target.setCustomValidity(e.target.value===$('#rPass').value?'':'x'));
  $('#rPass').addEventListener('input',()=>$('#rPass2').dispatchEvent(new Event('input')));
},
login(){
  $('#togglePw').onclick=()=>{const p=$('#lPass');p.type=p.type==='password'?'text':'password'};
},
async dashboard(){
  if(ROLE==='administrator'){
    location.href='admin.html';
    return;
  }
  const member=ROLE!=='water_officer';
  $('#dashboardTitle').textContent=member
    ?`${t('member_dashboard')}, ${USER_NAME.split(' ')[0]||''}`
    :t('officer_dashboard');
  $('#dashboardSubtitle').textContent=t(member?'member_dashboard_sub':'officer_dashboard_sub');
  $('#newReportLink').classList.toggle('d-none',!member);
  $('#dReportsLabel').textContent=t(member?'k_myrep':'a_reports');
  $('#dPendingLabel').textContent=t(member?'my_pending_reports':'a_pending');
  $('#dResolvedLabel').textContent=t(member?'my_resolved_reports':'a_resolved');
  $('#recentReportsTitle').textContent=t(member?'recent_rep':'a_recent');
  $('#recentReportsLink').href=member?'my-reports.html':'manage-reports.html';
  $('#recentReportsLink').textContent=t('view_all_reports');
  const notice=$('#dashboardNotice');
  let loading=false;
  const load=async()=>{
    if(loading)return;
    loading=true;
    try{
      const summary=await waterApi('/api/dashboard/');
      $('#dSources').textContent=summary.total_sources.toLocaleString();
      $('#dAvailable').textContent=summary.available_sources.toLocaleString();
      $('#dReports').textContent=summary.total_reports.toLocaleString();
      $('#dPending').textContent=summary.pending_reports.toLocaleString();
      $('#dResolved').textContent=summary.resolved_reports.toLocaleString();
      $('#dRegions').textContent=summary.regions_covered.toLocaleString();
      $('#dAlerts').textContent=summary.sources_needing_attention_total.toLocaleString();
      updateDashboardCharts(summary,{
        types:'chTrend',
        availability:'chStatus',
        reports:'chReportStatus',
      },'bar');
      $('#recent').innerHTML=summary.recent_reports.length
        ?summary.recent_reports.map(report=>`<tr>
          <td>${fmtDate(report.date_submitted)}</td>
          <td>${escapeHtml(report.title)}</td>
          <td>${escapeHtml(reportTypeLabel(report.report_type))}</td>
          <td>${reportLocation(report)}</td>
          <td>${rbadge(report.status)}</td>
        </tr>`).join('')
        :`<tr><td colspan="5" class="text-center text-muted py-4">${escapeHtml(t('no_reports'))}</td></tr>`;
      const attention=summary.sources_needing_attention;
      $('#alerts').innerHTML=attention.length
        ?attention.map(source=>`<a class="alert-item" href="${member?`source-details.html?id=${encodeURIComponent(source.id)}`:'manage-sources.html'}"><div><b>${escapeHtml(source.name)}</b><small class="d-block text-muted">${escapeHtml(source['town__name'])}</small></div>${badge(source.availability_status)}</a>`).join('')
        :`<p class="text-muted">${escapeHtml(t('no_alerts'))}</p>`;
      notice.className='alert d-none';
    }catch(error){
      showNotice(notice,t('dashboard_load_error'),'text-danger');
      notice.classList.remove('d-none');
    }finally{
      loading=false;
    }
  };
  await load();
  setInterval(()=>{if(!document.hidden)load()},60000);
},
sources(){
  const draw=async()=>{
    const params=new URLSearchParams();
    if($('#fSearch').value.trim())params.set('search',$('#fSearch').value.trim());
    if($('#fRegion').value)params.set('region',$('#fRegion').value);
    if($('#fType').value)params.set('source_type',$('#fType').value);
    if($('#fStatus').value)params.set('availability_status',$('#fStatus').value);
    try{
      const sources=await waterApi(`/api/water-sources/?${params.toString()}`);
      $('#count').textContent=sources.length;
      $('#grid').innerHTML=sources.length?sources.map(apiSourceCard).join(''):empty(params.toString()?t('none'):t('api_empty'));
    }catch(error){
      $('#count').textContent='0';
      showNotice($('#grid'),t('api_load_error'),'text-danger text-center py-5 w-100');
    }
  };
  waterApi('/api/locations/').then(regions=>{
    $('#fRegion').innerHTML=`<option value="">${escapeHtml(t('all_regions'))}</option>`+regions.map(region=>`<option value="${region.id}">${escapeHtml(region.name)}</option>`).join('');
  }).catch(()=>showNotice($('#grid'),t('api_load_error'),'text-danger text-center py-5 w-100'));
  let searchTimer;
  $('#fSearch').addEventListener('input',()=>{clearTimeout(searchTimer);searchTimer=setTimeout(draw,250)});
  $$('#fRegion,#fType,#fStatus').forEach(element=>element.addEventListener('change',draw));
  $('#fReset').onclick=()=>{$$('#fSearch,#fRegion,#fType,#fStatus').forEach(element=>element.value='');draw()};
  draw();
},
async map(){
  const m=osm('map',SL_CENTER,SL_ZOOM),layer=L.layerGroup().addTo(m),markers=new Map();
  const regionSelect=$('#mapRegion');
  let availabilityFilter='all',regionFilter=null,sources=[];
  const draw=()=>{
    layer.clearLayers();markers.clear();
    const visible=sources.filter(source=>
      (availabilityFilter==='all'||source.availability_status===availabilityFilter)&&
      (regionFilter===null||source.region===regionFilter),
    );
    visible.forEach(source=>{
      const coordinates=[Number(source.latitude),Number(source.longitude)];
      const popup=document.createElement('div');
      popup.innerHTML=`<b>${escapeHtml(source.name)}</b>
        <div>${escapeHtml(source.source_type_display)}</div>
        <div>${escapeHtml(source.town_name)}, ${escapeHtml(source.district_name)}, ${escapeHtml(source.region_name)}</div>
        <div><span class="dot ${source.availability_status} d-inline-block me-1"></span>${escapeHtml(t(`s_${source.availability_status}`))}</div>
        <small>${escapeHtml(source.description||t('no_description'))}</small><br>
        <small>${coordinates[0].toFixed(5)}, ${coordinates[1].toFixed(5)}</small><br>
        <a href="source-details.html?id=${encodeURIComponent(source.id)}">${escapeHtml(t('details'))}</a>`;
      markers.set(source.id,L.marker(coordinates,{icon:pin(source.availability_status)}).addTo(layer).bindPopup(popup));
    });
    $('#mapList').innerHTML=visible.map(source=>`<button class="map-item" data-id="${source.id}"><span class="d-flex align-items-center gap-2"><span class="dot ${source.availability_status}"></span><span><b>${escapeHtml(source.name)}</b><small class="d-block text-muted">${escapeHtml(source.town_name)}, ${escapeHtml(source.district_name)}</small></span></span>${badge(source.availability_status)}</button>`).join('')||empty(sources.length?t('none'):t('api_empty'));
    $$('.map-item').forEach(button=>button.onclick=()=>{
      const source=visible.find(item=>item.id===Number(button.dataset.id));
      if(!source)return;
      m.flyTo([Number(source.latitude),Number(source.longitude)],11);
      markers.get(source.id).openPopup();
    });
  };
  $$('[data-f]').forEach(button=>button.onclick=()=>{availabilityFilter=button.dataset.f;$$('[data-f]').forEach(item=>item.classList.toggle('active',item===button));draw()});
  regionSelect.onchange=()=>{regionFilter=regionSelect.value?Number(regionSelect.value):null;draw()};
  const sourceRequest=waterApi('/api/water-sources/').then(data=>{sources=data;draw()})
    .catch(()=>showNotice($('#mapList'),t('api_load_error'),'text-danger text-center py-4'));
  const regionRequest=waterApi('/api/regions/').then(regions=>{
    regionSelect.innerHTML=`<option value="">${escapeHtml(t('all_regions'))}</option>`+
      regions.map(region=>`<option value="${region.id}">${escapeHtml(region.name)}</option>`).join('');
  }).catch(()=>{
    const error=$('#mapError');
    error.textContent=t('locations_load_error');
    error.classList.remove('d-none');
  });
  await Promise.all([sourceRequest,regionRequest]);
  $('#locate').onclick=()=>navigator.geolocation?navigator.geolocation.getCurrentPosition(position=>{const coordinates=[position.coords.latitude,position.coords.longitude];m.flyTo(coordinates,11);L.circleMarker(coordinates,{color:C.blue,radius:9}).addTo(m).bindPopup(t('you_here')).openPopup()},()=>toast(t('msg_noloc'),'warning')):toast(t('msg_noloc'),'warning');
},
async details(){
  const id=qs('id');
  if(!id||!/^\d+$/.test(id)){
    $('#dError').textContent=t('source_not_found');
    $('#dError').classList.remove('d-none');
    $('#dReport').classList.add('d-none');
    return;
  }
  let source;
  try{
    source=await waterApi(`/api/water-sources/${encodeURIComponent(id)}/`);
  }catch(error){
    $('#dError').textContent=error.status===404?t('source_not_found'):t('api_load_error');
    $('#dError').classList.remove('d-none');
    $('#dReport').classList.add('d-none');
    return;
  }

  document.title=source.name+' | BiyoRaad';
  $('#dName').textContent=source.name;
  $('#dLoc').innerHTML=`<i class="bi bi-geo-alt"></i> ${escapeHtml(source.town_name)}, ${escapeHtml(source.district_name)}, ${escapeHtml(source.region_name)}`;
  $('#dBadge').innerHTML=badge(source.availability_status);
  $('#dDesc').textContent=source.description||t('no_description');
  const info=[
    ['i_type',source.source_type_display],
    ['i_region',source.region_name],
    ['i_district',source.district_name],
    ['i_town',source.town_name],
    ['i_lat',source.latitude],
    ['i_lng',source.longitude],
    ['i_date_added',fmtDate(source.date_added)],
  ];
  $('#dInfo').innerHTML=info.map(([key,value])=>`<div class="col-6"><div class="info-tile"><small>${t(key)}</small><b>${escapeHtml(value)}</b></div></div>`).join('');
  $('#dReport').href=`report.html?source=${encodeURIComponent(source.id)}`;

  if(window.L){
    const coordinates=[Number(source.latitude),Number(source.longitude)];
    const map=osm('miniMap',coordinates,12);
    L.marker(coordinates,{icon:pin(source.availability_status)}).addTo(map)
      .bindPopup(escapeHtml(source.name));
  }else{
    $('#miniMap').textContent=t('map_unavailable');
  }

  try{
    const related=await waterApi(`/api/water-sources/?region=${encodeURIComponent(source.region)}`);
    const otherSources=related.filter(item=>item.id!==source.id);
    $('#dRel').innerHTML=otherSources.length?otherSources.slice(0,3).map(apiSourceCard).join(''):empty(t('no_related_sources'));
  }catch(error){
    showNotice($('#dRel'),t('api_load_error'),'text-danger text-center py-4 w-100');
  }
},
async report(){
  const regionSelect=$('#rRegion');
  const districtSelect=$('#rDistrict');
  const townSelect=$('#rTown');
  const sourceSelect=$('#rSource');
  const submitButton=$('#reportSubmit');
  const notice=$('#reportNotice');
  let locations=[],sources=[];
  const showReportNotice=(message,type)=>{
    notice.className=`alert alert-${type}`;
    notice.textContent=message;
  };
  const hideReportNotice=()=>{notice.className='alert d-none';notice.textContent=''};
  const setOptions=(element,items,selected,label)=>{
    element.innerHTML=`<option value="">${escapeHtml(label)}</option>`+
      items.map(item=>`<option value="${item.id}">${escapeHtml(item.name)}</option>`).join('');
    element.value=selected?String(selected):'';
    element.disabled=items.length===0;
  };
  const updateSources=selected=>{
    const townId=Number(townSelect.value);
    setOptions(
      sourceSelect,
      sources.filter(source=>source.town===townId),
      selected,
      t('report_no_source'),
    );
    sourceSelect.disabled=false;
  };
  const updateTowns=selected=>{
    const region=locations.find(item=>item.id===Number(regionSelect.value));
    const district=region&&region.districts.find(item=>item.id===Number(districtSelect.value));
    setOptions(townSelect,district?district.towns:[],selected,t('select_town'));
    updateSources('');
  };
  const updateDistricts=selected=>{
    const region=locations.find(item=>item.id===Number(regionSelect.value));
    setOptions(districtSelect,region?region.districts:[],selected,t('select_district'));
    updateTowns('');
  };

  showReportNotice(t('report_loading'),'info');
  submitButton.disabled=true;
  try{
    locations=await waterApi('/api/locations/');
  }catch(error){
    showReportNotice(t('report_locations_error'),'danger');
    return;
  }
  try{
    sources=await waterApi('/api/water-sources/');
  }catch(error){
    showNotice($('#rSourceNotice'),t('report_sources_error'),'text-warning');
    $('#rSourceNotice').classList.remove('d-none');
  }

  setOptions(regionSelect,locations,'',t('select_region'));
  regionSelect.onchange=()=>updateDistricts('');
  districtSelect.onchange=()=>updateTowns('');
  townSelect.onchange=()=>updateSources('');
  const hasTowns=locations.some(region=>region.districts.some(district=>district.towns.length));
  submitButton.disabled=!hasTowns;

  const preselectedSource=sources.find(source=>source.id===Number(qs('source')));
  if(preselectedSource){
    regionSelect.value=String(preselectedSource.region);
    updateDistricts(preselectedSource.district);
    updateTowns(preselectedSource.town);
    updateSources(preselectedSource.id);
  }

  if(hasTowns)hideReportNotice();
  else showReportNotice(t('report_locations_empty'),'warning');

  FORMS.reportForm=async form=>{
    submitButton.disabled=true;
    showReportNotice(t('report_submitting'),'info');
    const report={
      title:$('#rTitle').value.trim(),
      description:$('#rDesc').value.trim(),
      report_type:$('#rType').value,
      town:Number(townSelect.value),
      water_source:sourceSelect.value?Number(sourceSelect.value):null,
    };
    try{
      await waterApi('/api/reports/',{
        method:'POST',
        body:JSON.stringify(report),
      });
      form.reset();
      showReportNotice(t('report_success'),'success');
      setTimeout(()=>{location.href='my-reports.html'},900);
    }catch(error){
      showReportNotice(error.message||t('report_error'),'danger');
      submitButton.disabled=!hasTowns;
    }
  };
},
async myreports(){
  const rows=$('#mrBody');
  const notice=$('#mrNotice');
  let reports=[];
  const draw=()=>{
    const status=$('#mrFilter').value;
    const filtered=reports.filter(report=>!status||report.status===status);
    rows.innerHTML=filtered.length?filtered.map(report=>`<tr>
      <td>${fmtDate(report.date_submitted)}</td>
      <td>${escapeHtml(report.title)}</td>
      <td>${escapeHtml(reportTypeLabel(report.report_type))}</td>
      <td>${reportLocation(report)}</td>
      <td>${rbadge(report.status)}</td>
      <td class="text-end"><button class="btn btn-sm btn-light" data-view="${report.id}" aria-label="${t('details')}"><i class="bi bi-eye"></i></button></td>
    </tr>`).join(''):`<tr><td colspan="6" class="text-center text-muted py-4">${escapeHtml(reports.length?t('none'):t('reports_empty'))}</td></tr>`;
    $$('[data-view]').forEach(button=>button.onclick=()=>{
      const report=reports.find(item=>item.id===Number(button.dataset.view));
      $('#vBody').innerHTML=`
        <p><b>${escapeHtml(report.title)}</b><br><span class="text-muted">${escapeHtml(reportTypeLabel(report.report_type))} &middot; ${fmtDate(report.date_submitted)}</span></p>
        <p>${escapeHtml(report.description)}</p>
        <p><b>${escapeHtml(t('report_location'))}:</b> ${reportLocation(report)}</p>
        <p><b>${escapeHtml(t('report_source_optional'))}:</b> ${escapeHtml(report.water_source_name||t('report_no_source'))}</p>
        ${rbadge(report.status)}`;
      new bootstrap.Modal('#viewModal').show();
    });
  };
  $('#mrFilter').onchange=draw;
  showNotice(notice,t('reports_loading'),'text-muted');
  notice.classList.remove('d-none');
  try{
    reports=await waterApi('/api/reports/');
    notice.className='alert d-none';
    draw();
  }catch(error){
    showNotice(notice,t('reports_error'),'text-danger');
  }
},
profile(){
  const name=document.body.dataset.userName||'';
  $('#pAvatar').textContent=name.split(' ').map(w=>w[0]).slice(0,2).join('');
  $('#pName').textContent=name;
  $('#pEmail').textContent=document.body.dataset.userEmail||'';
  $('#pRole').textContent=ROLE==='administrator'?t('role_admin'):ROLE==='water_officer'?t('role_officer'):t('role_user');
  $('#pReports').textContent=document.body.dataset.reportCount||'0';
},
async admin(){
  const notice=$('#adminDashNotice');
  let loading=false;
  const load=async()=>{
    if(loading)return;
    loading=true;
    try{
      const summary=await waterApi('/api/dashboard/');
      $('#aUsers').textContent=summary.total_users.toLocaleString();
      $('#aSources').textContent=summary.total_sources.toLocaleString();
      $('#aAvailable').textContent=summary.available_sources.toLocaleString();
      $('#aReports').textContent=summary.total_reports.toLocaleString();
      $('#aPending').textContent=summary.pending_reports.toLocaleString();
      $('#aResolved').textContent=summary.resolved_reports.toLocaleString();
      $('#aRegions').textContent=summary.regions_covered.toLocaleString();
      updateDashboardCharts(summary,{
        types:'chTypes',
        availability:'chSourceStatus',
        reports:'chReportStatus',
      },'doughnut');
      $('#aRecent').innerHTML=summary.recent_reports.length
        ?summary.recent_reports.map(report=>`<tr>
          <td>${escapeHtml(report.submitted_by_name)}</td>
          <td><b>${escapeHtml(report.title)}</b><small class="d-block text-muted">${escapeHtml(reportTypeLabel(report.report_type))}</small></td>
          <td>${reportLocation(report)}</td>
          <td>${rbadge(report.status)}</td>
        </tr>`).join('')
        :`<tr><td colspan="4" class="text-center text-muted py-4">${escapeHtml(t('no_reports'))}</td></tr>`;
      const attention=summary.sources_needing_attention;
      $('#aAttn').innerHTML=attention.length
        ?attention.map(source=>`<a class="alert-item" href="manage-sources.html"><div><b>${escapeHtml(source.name)}</b><small class="d-block text-muted">${escapeHtml(source['town__name'])}</small></div>${badge(source.availability_status)}</a>`).join('')
        :`<p class="text-muted">${escapeHtml(t('no_alerts'))}</p>`;
      notice.className='alert d-none';
    }catch(error){
      showNotice(notice,t('dashboard_load_error'),'text-danger');
      notice.classList.remove('d-none');
    }finally{
      loading=false;
    }
  };
  await load();
  setInterval(()=>{if(!document.hidden)load()},60000);
},
async managesources(){
  let editingId=null;
  let locations=[];
  let sources=[];
  const modal=new bootstrap.Modal('#srcModal');
  const regionSelect=$('#s_region'),districtSelect=$('#s_district'),townSelect=$('#s_town');
  const canDelete=document.body.dataset.userRole==='administrator';
  const setOptions=(element,items,selected,label)=>{
    element.innerHTML=`<option value="">${escapeHtml(label)}</option>`+items.map(item=>`<option value="${item.id}">${escapeHtml(item.name)}</option>`).join('');
    element.value=selected?String(selected):'';
    element.disabled=items.length===0;
  };
  const updateTowns=selectedTown=>{
    const region=locations.find(item=>item.id===Number(regionSelect.value));
    const district=region&&region.districts.find(item=>item.id===Number(districtSelect.value));
    setOptions(townSelect,district?district.towns:[],selectedTown,t('select_town'));
  };
  const updateDistricts=(selectedDistrict,selectedTown)=>{
    const region=locations.find(item=>item.id===Number(regionSelect.value));
    setOptions(districtSelect,region?region.districts:[],selectedDistrict,t('select_district'));
    updateTowns(selectedTown);
  };
  const showFormError=message=>{
    const error=$('#srcError');
    error.textContent=message;
    error.classList.remove('d-none');
  };
  const draw=async()=>{
    const params=new URLSearchParams();
    if($('#msSearch').value.trim())params.set('search',$('#msSearch').value.trim());
    try{
      sources=await waterApi(`/api/water-sources/?${params.toString()}`);
      const deleteButton=source=>canDelete?`<button class="btn btn-sm btn-light text-danger" data-delete="${source.id}" aria-label="${t('delete')}"><i class="bi bi-trash"></i></button>`:'';
      $('#msBody').innerHTML=sources.length?sources.map(source=>`<tr>
        <td><b>${escapeHtml(source.name)}</b><small class="d-block text-muted">${escapeHtml(source.source_type_display)}</small></td>
        <td>${escapeHtml(source.town_name)}, ${escapeHtml(source.district_name)}, ${escapeHtml(source.region_name)}</td>
        <td>${badge(source.availability_status)}</td>
        <td>${escapeHtml(source.latitude)}, ${escapeHtml(source.longitude)}</td>
        <td>${fmtDate(source.date_added)}</td>
        <td class="text-end text-nowrap"><button class="btn btn-sm btn-light" data-edit="${source.id}" aria-label="${t('edit')}"><i class="bi bi-pencil"></i></button> ${deleteButton(source)}</td>
      </tr>`).join(''):`<tr><td colspan="6" class="text-center text-muted py-4">${escapeHtml(params.toString()?t('none'):t('api_empty'))}</td></tr>`;
      $$('[data-edit]').forEach(button=>button.onclick=()=>open(Number(button.dataset.edit)));
      $$('[data-delete]').forEach(button=>button.onclick=async()=>{
        if(!confirm(t('confirm_del')))return;
        try{
          await waterApi(`/api/water-sources/${button.dataset.delete}/`,{method:'DELETE'});
          toast(t('msg_deleted'));
          await draw();
        }catch(error){
          toast(t('api_save_error'),'danger');
        }
      });
    }catch(error){
      $('#msBody').innerHTML=`<tr><td colspan="6" class="text-center text-danger py-4">${escapeHtml(t('api_load_error'))}</td></tr>`;
    }
  };
  const open=id=>{
    editingId=id;
    const source=id?sources.find(item=>item.id===id):null;
    $('#srcError').classList.add('d-none');
    $('#srcError').textContent='';
    $('#s_name').value=source?source.name:'';
    $('#s_type').value=source?source.source_type:'well';
    $('#s_status').value=source?source.availability_status:'available';
    $('#s_lat').value=source?source.latitude:'';
    $('#s_lng').value=source?source.longitude:'';
    $('#s_description').value=source?source.description:'';
    setOptions(regionSelect,locations,source?source.region:'',t('select_region'));
    updateDistricts(source?source.district:'',source?source.town:'');
    $('#srcTitle').textContent=t(id?'edit':'add_source');
    modal.show();
  };
  regionSelect.onchange=()=>updateDistricts('','');
  districtSelect.onchange=()=>updateTowns('');
  $('#msAdd').onclick=()=>open(null);
  $('#msSearch').oninput=draw;
  FORMS.srcForm=async()=>{
    const source={
      name:$('#s_name').value.trim(),
      source_type:$('#s_type').value,
      region:regionSelect.value,
      district:districtSelect.value,
      town:townSelect.value,
      latitude:$('#s_lat').value,
      longitude:$('#s_lng').value,
      availability_status:$('#s_status').value,
      description:$('#s_description').value.trim(),
    };
    try{
      await waterApi(
        editingId?`/api/water-sources/${editingId}/`:'/api/water-sources/',
        {method:editingId?'PUT':'POST',body:JSON.stringify(source)},
      );
      modal.hide();
      toast(t('msg_saved'));
      await draw();
    }catch(error){
      showFormError(error.message||t('api_save_error'));
    }
  };
  try{
    locations=await waterApi('/api/locations/');
    const hasTowns=locations.some(region=>region.districts.some(district=>district.towns.length));
    if(!hasTowns){
      const warning=$('#msLocationWarning');
      warning.textContent=t('location_setup');
      warning.classList.remove('d-none');
      $('#msAdd').disabled=true;
    }
    await draw();
  }catch(error){
    const warning=$('#msLocationWarning');
    warning.textContent=t('api_load_error');
    warning.classList.remove('d-none');
    $('#msAdd').disabled=true;
    await draw();
  }
},
async managelocations(){
  const modal=new bootstrap.Modal('#locationModal');
  let regions=[],districts=[],towns=[];
  const setOptions=(element,items,selected,label)=>{
    element.innerHTML=`<option value="">${escapeHtml(label)}</option>`+
      items.map(item=>`<option value="${item.id}">${escapeHtml(item.name)}</option>`).join('');
    element.value=selected?String(selected):'';
    element.disabled=items.length===0;
  };
  const updateTownDistricts=selected=>{
    const regionId=Number($('#townRegion').value);
    setOptions(
      $('#townDistrict'),
      districts.filter(district=>district.region===regionId),
      selected,
      t('select_district'),
    );
    $('#townAdd').disabled=$('#townDistrict').options.length<=1;
  };
  const loadLocations=async()=>{
    try{
      [regions,districts,towns]=await Promise.all([
        waterApi('/api/regions/'),
        waterApi('/api/districts/'),
        waterApi('/api/towns/'),
      ]);
      setOptions($('#districtRegion'),regions,'',t('select_region'));
      setOptions($('#townRegion'),regions,'',t('select_region'));
      setOptions($('#editRegion'),regions,'',t('select_region'));
      $('#districtAdd').disabled=regions.length===0;
      updateTownDistricts('');
      draw();
      $('#locationError').classList.add('d-none');
    }catch(error){
      $('#locationError').textContent=t('locations_load_error');
      $('#locationError').classList.remove('d-none');
      $('#districtAdd').disabled=true;
      $('#townAdd').disabled=true;
    }
  };
  const actions=(kind,id)=>`<button type="button" class="btn btn-sm btn-light" data-location-edit="${kind}" data-location-id="${id}" aria-label="${t('edit_item')}"><i class="bi bi-pencil"></i></button> <button type="button" class="btn btn-sm btn-light text-danger" data-location-delete="${kind}" data-location-id="${id}" aria-label="${t('delete')}"><i class="bi bi-trash"></i></button>`;
  const draw=()=>{
    $('#regionRows').innerHTML=regions.map(region=>`<tr><td>${escapeHtml(region.name)}</td><td class="text-end text-nowrap">${actions('region',region.id)}</td></tr>`).join('')||`<tr><td colspan="2" class="text-muted">${escapeHtml(t('api_empty_locations'))}</td></tr>`;
    $('#districtRows').innerHTML=districts.map(district=>`<tr><td>${escapeHtml(district.name)}</td><td>${escapeHtml(district.region_name)}</td><td class="text-end text-nowrap">${actions('district',district.id)}</td></tr>`).join('')||`<tr><td colspan="3" class="text-muted">${escapeHtml(t('api_empty_locations'))}</td></tr>`;
    $('#townRows').innerHTML=towns.map(town=>`<tr><td>${escapeHtml(town.name)}</td><td>${escapeHtml(town.district_name)}</td><td class="text-end text-nowrap">${actions('town',town.id)}</td></tr>`).join('')||`<tr><td colspan="3" class="text-muted">${escapeHtml(t('api_empty_locations'))}</td></tr>`;
    $$('[data-location-edit]').forEach(button=>button.onclick=()=>openEdit(button.dataset.locationEdit,Number(button.dataset.locationId)));
    $$('[data-location-delete]').forEach(button=>button.onclick=()=>removeLocation(button.dataset.locationDelete,Number(button.dataset.locationId)));
  };
  const refresh=async()=>{
    await loadLocations();
  };
  const createLocation=async(kind,data,form)=>{
    try{
      await waterApi(`/api/${kind}/`,{method:'POST',body:JSON.stringify(data)});
      form.reset();
      await refresh();
      toast(t('msg_saved'));
    }catch(error){
      toast(escapeHtml(error.message||t('api_save_error')),'danger');
    }
  };
  const removeLocation=async(kind,id)=>{
    const message=kind==='region'?t('confirm_region_delete'):kind==='district'?t('confirm_district_delete'):t('confirm_del');
    const endpoint=kind==='region'?'regions':kind==='district'?'districts':'towns';
    if(!confirm(message))return;
    try{
      await waterApi(`/api/${endpoint}/${id}/`,{method:'DELETE'});
      await refresh();
      toast(t('msg_deleted'));
    }catch(error){
      toast(escapeHtml(error.message||t('api_save_error')),'danger');
    }
  };
  const openEdit=(kind,id)=>{
    const items={region:regions,district:districts,town:towns};
    const item=items[kind].find(location=>location.id===id);
    if(!item)return;
    $('#locationFormError').classList.add('d-none');
    $('#locationEditForm button[type="submit"]').disabled=false;
    $('#editLocationKind').value=kind;
    $('#editLocationId').value=id;
    $('#editLocationName').value=item.name;
    $('#editRegionGroup').classList.toggle('d-none',kind==='region');
    $('#editDistrictGroup').classList.toggle('d-none',kind!=='town');
    $('#editRegion').required=kind!=='region';
    $('#editDistrict').required=kind==='town';
    $('#locationModalTitle').textContent=`${t('edit_location')} - ${t(kind==='region'?'i_region':kind==='district'?'i_district':'i_town')}`;
    if(kind==='district'){
      setOptions($('#editRegion'),regions,item.region,t('select_region'));
    }
    if(kind==='town'){
      const district=districts.find(entry=>entry.id===item.district);
      setOptions($('#editRegion'),regions,district?district.region:'',t('select_region'));
      const regionId=Number($('#editRegion').value);
      const availableDistricts=districts.filter(entry=>entry.region===regionId);
      setOptions($('#editDistrict'),availableDistricts,item.district,t('select_district'));
      $('#locationEditForm button[type="submit"]').disabled=availableDistricts.length===0;
    }
    modal.show();
  };
  $('#districtRegion').onchange=()=>{$('#districtAdd').disabled=!$('#districtRegion').value};
  $('#townRegion').onchange=()=>updateTownDistricts('');
  $('#editRegion').onchange=()=>{
    const regionId=Number($('#editRegion').value);
    const availableDistricts=districts.filter(district=>district.region===regionId);
    setOptions($('#editDistrict'),availableDistricts,'',t('select_district'));
    if($('#editLocationKind').value==='town')$('#locationEditForm button[type="submit"]').disabled=availableDistricts.length===0;
  };
  FORMS.regionForm=form=>createLocation('regions',{name:$('#regionName').value.trim()},form);
  FORMS.districtForm=form=>createLocation('districts',{
    name:$('#districtName').value.trim(),
    region:Number($('#districtRegion').value),
  },form);
  FORMS.townForm=form=>createLocation('towns',{
    name:$('#townName').value.trim(),
    district:Number($('#townDistrict').value),
  },form);
  FORMS.locationEditForm=async()=>{
    const kind=$('#editLocationKind').value;
    const body={name:$('#editLocationName').value.trim()};
    if(kind==='district')body.region=Number($('#editRegion').value);
    if(kind==='town')body.district=Number($('#editDistrict').value);
    try{
      await waterApi(`/api/${kind==='region'?'regions':kind==='district'?'districts':'towns'}/${$('#editLocationId').value}/`,{
        method:'PATCH',
        body:JSON.stringify(body),
      });
      modal.hide();
      await refresh();
      toast(t('msg_saved'));
    }catch(error){
      $('#locationFormError').textContent=error.message||t('api_save_error');
      $('#locationFormError').classList.remove('d-none');
    }
  };
  await loadLocations();
},
async billing(){
  const notice=$('#bNotice');
  const staff=ROLE==='administrator'||ROLE==='water_officer';
  const money=v=>Number(v).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
  const say=(msg,type)=>{notice.className=`alert alert-${type}`;notice.textContent=msg};
  const empty=n=>`<tr><td colspan="${n}" class="text-center text-muted py-4">${escapeHtml(t('bill_empty'))}</td></tr>`;
  const stBadge=s=>`<span class="status-badge ${s==='paid'?'st-available':s==='overdue'?'st-empty':s==='partial'?'st-low':'st-under_maintenance'}">${escapeHtml(t('bill_st_'+s))}</span>`;
  let bills=[],meters=[],payments=[];
  const load=async()=>{
    try{
      const [b,m,p,d]=await Promise.all([waterApi('/api/bills/'),waterApi('/api/meters/'),waterApi('/api/payments/'),waterApi('/api/dashboard/')]);
      bills=b;meters=m;payments=p;draw(d.billing||{});
    }catch(error){say(error.message,'danger')}
  };
  const draw=summary=>{
    const stat=(label,value)=>`<div class="col-6 col-lg-3"><div class="br-card p-3"><small class="text-muted">${escapeHtml(label)}</small><div class="h4 mb-0">${escapeHtml(value)}</div></div></div>`;
    $('#bStats').innerHTML=stat(t('bill_total_billed'),money(summary.total_billed||0))+stat(t('bill_collected'),money(summary.total_collected||0))+stat(t('bill_outstanding'),money(summary.outstanding||0))+stat(t('bill_unpaid_n'),String(summary.unpaid_bills||0));
    $('#bBody').innerHTML=bills.length?bills.map(b=>`<tr><td>${fmtDate(b.reading_date)}</td><td>${escapeHtml(b.meter_number)}</td><td>${money(b.consumption)}</td><td>${money(b.amount)}</td><td>${money(b.balance)}</td><td>${fmtDate(b.due_date)}</td><td>${stBadge(b.status)}</td><td class="text-end">${b.status==='paid'?'':`<button class="btn btn-sm btn-teal" data-pay="${b.id}">${escapeHtml(t('bill_pay_short'))}</button>`}</td></tr>`).join(''):empty(8);
    $('#mBody').innerHTML=meters.length?meters.map(m=>`<tr><td>${escapeHtml(m.meter_number)}</td><td>${escapeHtml(m.customer_name)}</td><td>${escapeHtml(m.water_source_name||'-')}</td><td>${money(m.last_reading)}</td><td>${escapeHtml(t('bill_ms_'+m.status))}</td></tr>`).join(''):empty(5);
    $('#pBody').innerHTML=payments.length?payments.map(p=>`<tr><td>${fmtDate(p.paid_at)}</td><td>#${p.bill}</td><td>${money(p.amount)}</td><td>${escapeHtml(p.method_display)}</td><td>${escapeHtml(p.reference||'-')}</td></tr>`).join(''):empty(5);
    $$('[data-pay]').forEach(btn=>btn.onclick=()=>{
      const bill=bills.find(x=>x.id===Number(btn.dataset.pay));
      $('#payForm').dataset.bill=bill.id;
      $('#pAmount').value=bill.balance;$('#pAmount').max=bill.balance;
      $('#payInfo').textContent=`#${bill.id} · ${bill.meter_number} · ${t('bill_balance')}: ${money(bill.balance)}`;
      new bootstrap.Modal('#payModal').show();
    });
  };
  if(staff){
    $('#bStaff').classList.remove('d-none');
    $('#rDate').value=new Date().toISOString().slice(0,10);
  }
  const fillMeters=()=>{$('#rMeter').innerHTML=meters.filter(m=>m.status==='active').map(m=>`<option value="${m.id}">${escapeHtml(m.meter_number)} - ${escapeHtml(m.customer_name)}</option>`).join('')};
  FORMS.readingForm=async()=>{
    try{
      await waterApi('/api/usages/',{method:'POST',body:JSON.stringify({meter:Number($('#rMeter').value),reading_date:$('#rDate').value,current_reading:$('#rCurrent').value})});
      $('#rCurrent').value='';toast(t('bill_saved'));await load();fillMeters();
    }catch(error){say(error.message,'danger')}
  };
  FORMS.payForm=async form=>{
    try{
      await waterApi('/api/payments/',{method:'POST',body:JSON.stringify({bill:Number(form.dataset.bill),amount:$('#pAmount').value,method:$('#pMethod').value,reference:$('#pRef').value.trim()})});
      bootstrap.Modal.getInstance($('#payModal')).hide();$('#pRef').value='';toast(t('bill_paid_ok'));await load();
    }catch(error){toast(escapeHtml(error.message),'danger')}
  };
  await load();fillMeters();
},
async managereports(){
  const rows=$('#mrBody');
  const notice=$('#mrNotice');
  const statuses=['pending','under_review','resolved','rejected'];
  let reports=[];
  const showReportNotice=(message,type)=>{
    notice.className=`alert alert-${type}`;
    notice.textContent=message;
  };
  const draw=()=>{
    const status=$('#mrStatus').value;
    const query=$('#mrSearch').value.trim().toLowerCase();
    const filtered=reports.filter(report=>
      (!status||report.status===status)&&
      (!query||[
        report.title,
        report.description,
        reportTypeLabel(report.report_type),
        report.submitted_by_name,
        report.region_name,
        report.district_name,
        report.town_name,
        report.water_source_name||'',
      ].join(' ').toLowerCase().includes(query)),
    );
    rows.innerHTML=filtered.length?filtered.map(report=>`<tr>
      <td>${fmtDate(report.date_submitted)}</td>
      <td>${escapeHtml(report.submitted_by_name)}</td>
      <td><b>${escapeHtml(report.title)}</b><small class="d-block text-muted">${escapeHtml(reportTypeLabel(report.report_type))}</small><small class="d-block">${escapeHtml(report.description)}</small></td>
      <td>${reportLocation(report)}</td>
      <td>${escapeHtml(report.water_source_name||t('report_no_source'))}</td>
      <td><select class="form-select form-select-sm report-status" data-id="${report.id}" aria-label="${escapeHtml(t('col_status'))}">${statuses.map(value=>`<option value="${value}" ${value===report.status?'selected':''}>${escapeHtml(t(`r_${value}`))}</option>`).join('')}</select></td>
    </tr>`).join(''):`<tr><td colspan="6" class="text-center text-muted py-4">${escapeHtml(reports.length?t('none'):t('reports_empty'))}</td></tr>`;
    $$('.report-status').forEach(select=>select.onchange=async()=>{
      const report=reports.find(item=>item.id===Number(select.dataset.id));
      const previousStatus=report.status;
      select.disabled=true;
      try{
        const updated=await waterApi(`/api/reports/${report.id}/`,{
          method:'PATCH',
          body:JSON.stringify({status:select.value}),
        });
        report.status=updated.status;
        showReportNotice(t('msg_updated'),'success');
        draw();
      }catch(error){
        select.value=previousStatus;
        select.disabled=false;
        showReportNotice(error.message||t('report_status_error'),'danger');
      }
    });
  };
  $('#mrStatus').onchange=draw;
  $('#mrSearch').oninput=draw;
  showReportNotice(t('reports_loading'),'info');
  try{
    reports=await waterApi('/api/reports/');
    notice.className='alert d-none';
    draw();
  }catch(error){
    showReportNotice(t('reports_error'),'danger');
  }
},
async about(){
  try{
    const sources=await waterApi('/api/water-sources/');
    $('#abSources').textContent=sources.length;
    $('#abRegions').textContent=new Set(sources.map(source=>source.region)).size;
    $('#abAvailable').textContent=sources.filter(source=>source.availability_status==='available').length;
    $('#abTypes').textContent=new Set(sources.map(source=>source.source_type)).size;
    $('#aboutDataError').textContent='';
  }catch(error){
    $('#abSources').textContent='—';
    $('#abRegions').textContent='—';
    $('#abAvailable').textContent='—';
    $('#abTypes').textContent='—';
    $('#aboutDataError').textContent=t('api_load_error');
  }
},
contact(){
  const OFF=[9.5610,44.0640];const m=osm('offMap',OFF,13);L.marker(OFF,{icon:pin('available')}).addTo(m).bindPopup('BiyoRaad HQ');
  FORMS.contactForm=f=>{f.reset();f.classList.remove('was-validated');toast(t('msg_sent'))};
}
};
document.addEventListener('DOMContentLoaded',()=>{const p=PAGES[document.body.dataset.page];if(p)p();applyI18n()});
