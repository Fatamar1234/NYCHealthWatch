from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, dash_table

ROOT = Path(__file__).resolve().parent
DATA = pd.read_csv(ROOT / 'healthcare.csv')
POLICY = pd.read_csv(ROOT / 'policies.csv')
app = Dash(__name__, title='NYC HealthWatch')
server = app.server
SOURCE = 'https://www.nyc.gov/assets/operations/downloads/pdf/mmr2026/hhc.pdf'
OPEN = 'https://data.cityofnewyork.us/City-Government/Mayor-s-Management-Report-Agency-Performance-Indic/rbed-zzin'

def fmt(v, unit):
    return 'Not available' if pd.isna(v) else (f'{v:,.1f}%' if unit == '%' else f'{v:,.0f}' + (' days' if unit == 'days' else ''))

def panel(*children):
    return html.Div(list(children), className='panel')

APPOINTMENTS = {'Adult medicine appointment availability':'Adult medicine', 'Pediatric appointment availability':'Pediatrics'}

def appointment_panel():
    d=DATA[DATA.metric.isin(APPOINTMENTS)].copy()
    d['service']=d.metric.map(APPOINTMENTS)
    fig=px.line(d.sort_values('year'),x='year',y='value',color='service',markers=True,labels={'year':'Fiscal year','value':'Calendar days to appointment','service':'Service'},color_discrete_sequence=['#087e83','#5365a0'])
    fig.update_traces(mode='lines+markers',hovertemplate='FY %{x}<br>%{y} days<extra>%{fullData.name}</extra>')
    fig.add_vrect(x0=2025.55,x1=2026.35,fillcolor='#e5ae54',opacity=.17,line_width=0)
    fig.update_layout(template='plotly_white',height=380,xaxis=dict(dtick=1,range=[2021.8,2026.35]),yaxis=dict(rangemode='tozero'),legend=dict(orientation='h',y=1.12),margin=dict(t=45,b=45,l=55,r=20))
    rows=[]
    for metric,service in APPOINTMENTS.items():
        v=d[d.metric==metric].set_index('year').value
        a,b=v[2025],v[2026]
        rows.append({'service':service,**{str(i):int(v[i]) for i in range(2022,2027)},'change':f'{b-a:+.0f} days','outcome':'Shorter wait — improved availability' if b<a else 'Longer wait' if b>a else 'No change'})
    cols=[{'name':'Service','id':'service'}]+[{'name':f'FY {i} (days)','id':str(i)} for i in range(2022,2027)]+[{'name':'Change vs FY 2025','id':'change'},{'name':'Observed outcome','id':'outcome'}]
    return panel(html.Div('APPOINTMENT ACCESS',className='eyebrow'),html.H2('Are appointments becoming easier to get?'),html.P('Yes, the reported availability measure improved for adult medicine and pediatrics in FY 2026 compared with FY 2025. This measures scheduling availability, not whether every patient successfully booked or attended an appointment.'),html.Div([panel(html.Div('Adult medicine',className='muted'),html.H2('9 days'),html.P('4 days shorter; meets the 14-day FY 2026 target')),panel(html.Div('Pediatrics',className='muted'),html.H2('13 days'),html.P('4 days shorter; still above the 5-day FY 2026 target')),panel(html.Div('Patients unable to book',className='muted'),html.H2('Not reported'),html.P('No patient-level booking success rate in this dataset.'))],className='kpis'),html.H3('Appointment availability over time'),dcc.Graph(figure=fig,config={'displaylogo':False}),html.P('Lower is better. Values are calendar days until the third next available new appointment. Shaded FY 2026 includes six months before Mamdani took office.',className='muted'),html.H3('Appointment availability by fiscal year'),dash_table.DataTable(data=rows,columns=cols,style_table={'overflowX':'auto'},style_cell={'textAlign':'left','padding':'12px','whiteSpace':'normal','height':'auto','minWidth':'85px'},style_header={'fontWeight':'bold','backgroundColor':'#eaf2f2'},style_data_conditional=[{'if':{'column_id':'outcome'},'color':'#08726b','fontWeight':'bold'}]),html.P([html.A('Source: NYC Health + Hospitals FY 2026 Mayor’s Management Report',href=SOURCE,target='_blank')],className='muted'))

def findings_panel():
    return panel(html.Div('THE OUTCOME',className='eyebrow'),html.H2('What does the evidence tell us?'),html.Ol([html.Li([html.Strong('Appointment availability improved: '),'Adult medicine fell from 13 to 9 days; pediatrics fell from 17 to 13 days (FY 2025 to FY 2026).']),html.Li([html.Strong('Primary care reach increased: '),'Reported primary care patients rose from 459,441 to 461,593.']),html.Li([html.Strong('Other access indicators were mixed: '),'NYC Care enrollment fell from 140,222 to 123,124; total unique patients fell from 1,191,776 to 1,170,529. These counts alone do not establish why access changed.']),html.Li([html.Strong('Emergency and continuing care: '),'Fewer emergency patients left unseen; behavioral health follow-up and HIV retention increased.']),html.Li([html.Strong('Maternal health: '),'Prenatal screening met the 90% target, but postpartum screening remained below it.']),html.Li([html.Strong('Financial access and experience: '),'Insurance or financial assistance enrollment among uninsured patients increased, and post-acute satisfaction rose.']),html.Li([html.Strong('Patient booking success is unknown: '),'The report does not provide the share of people who obtained, could not obtain, or attended an appointment.']),html.Li([html.Strong('Mamdani-specific impact is not established: '),'FY 2026 spans July 2025–June 2026. Monthly data after January 1, 2026 and a suitable historical comparison are needed to assess administration-specific changes.'])]),html.P('Outcome: the public hospital system reported shorter appointment availability times, but the available annual data cannot establish that healthcare improved citywide or that the mayor caused the change.',className='notice'))

def story_context():
    return panel(html.Div('THE QUESTION',className='eyebrow'),html.H2('Imagine needing a doctor, but having to wait weeks.'),html.P('A parent trying to schedule a checkup for their child and an adult looking for primary care face the same question: how soon is an appointment available? These are illustrative situations, not individual patient records.'),html.P('Zohran Mamdani took office on January 1, 2026. We examine how appointment access and other reported measures changed around that transition, using the municipal hospital system’s annual data.'),html.Div([html.Strong('2022–2025: historical baseline  |  2026: transition year'),html.P('The fiscal year ends June 30. FY 2026 includes six months before and six months after inauguration.')],className='notice'))

def reach_panel():
    metrics=['Primary care patients','Unique patients','NYC Care enrollment']
    d=DATA[DATA.metric.isin(metrics)].copy()
    p=d.pivot(index='metric',columns='year',values='value').loc[metrics]
    fig=go.Figure()
    for m in metrics:
        r=p.loc[m]; fig.add_trace(go.Scatter(x=r.index,y=r.values/r[2025]*100,name=m,mode='lines+markers',customdata=r.values,hovertemplate='FY %{x}<br>Reported count: %{customdata:,.0f}<br>Index: %{y:.1f}<extra>%{fullData.name}</extra>'))
    fig.add_hline(y=100,line_dash='dot'); fig.add_vrect(x0=2025.5,x1=2026.4,fillcolor='#e5ae54',opacity=.15,line_width=0)
    fig.update_layout(template='plotly_white',height=380,xaxis=dict(dtick=1),yaxis_title='Index (FY 2025 = 100)',legend=dict(orientation='h',y=-.2),margin=dict(t=20,b=85,l=55,r=20))
    rows=[{'indicator':m,'before':f'{p.loc[m,2025]:,.0f}','after':f'{p.loc[m,2026]:,.0f}','change':f'{p.loc[m,2026]-p.loc[m,2025]:+,.0f}'} for m in metrics]
    return panel(html.Div('WHO IS REACHED?',className='eyebrow'),html.H2('Shorter waits are only part of the story.'),html.P('If appointments become available sooner, are more people receiving care? The reported primary care patient count rose, while total unique patients and NYC Care enrollment fell. These measures describe different populations and cannot tell us why people did or did not access care.'),dcc.Graph(figure=fig,config={'displaylogo':False}),html.P('Index values compare each measure with its own FY 2025 baseline; 100 means no change. Hover for actual counts.',className='muted'),dash_table.DataTable(data=rows,columns=[{'name':n,'id':k} for k,n in [('indicator','Indicator'),('before','FY 2025'),('after','FY 2026'),('change','Change')]],style_table={'overflowX':'auto'},style_cell={'padding':'12px','textAlign':'left','whiteSpace':'normal'},style_header={'fontWeight':'bold','backgroundColor':'#eaf2f2'}))

def story_policy():
    return panel(html.Div('THE POLICY RESPONSE',className='eyebrow'),html.H2('What actions followed the transition?'),html.P('These announcements occurred after the FY 2026 reporting period ended. They cannot explain changes already recorded in that fiscal year. Future observations will be needed to evaluate their outcomes.'),html.Div([html.Article([html.Div(r.date,className='eyebrow'),html.H3(r.title),html.P(r.description),html.A('Official announcement',href=r.source,target='_blank')],className='event') for r in POLICY.itertuples()]))


def medical_panel(title, intro, metrics, takeaway, targets=None):
    d=DATA[DATA.metric.isin(metrics)].copy().sort_values('year')
    fig=px.line(d,x='year',y='value',color='metric',markers=True,labels={'year':'Fiscal year','value':'Percent (%)','metric':'Measure'})
    fig.update_traces(connectgaps=False,hovertemplate='FY %{x}<br>%{y:.1f}%<extra>%{fullData.name}</extra>')
    fig.add_vrect(x0=2025.5,x1=2026.45,fillcolor='#e5ae54',opacity=.15,line_width=0)
    fig.update_layout(template='plotly_white',height=380,xaxis=dict(dtick=1,range=[2021.8,2026.45]),legend=dict(orientation='h',y=-.23),margin=dict(t=25,b=100,l=55,r=20))
    if targets is not None and len(set(targets.values()))==1:
        fig.add_hline(y=next(iter(targets.values())),line_dash='dot',annotation_text='FY 2026 target')
    rows=[]
    for m in metrics:
        v=d[d.metric==m].set_index('year').value
        row={'measure':m,'before':fmt(v[2025],'%'),'after':fmt(v[2026],'%'),'change':f'{v[2026]-v[2025]:+.1f} pp'}
        if targets: row['target']=fmt(targets.get(m,float('nan')),'%')
        rows.append(row)
    cols=[{'name':n,'id':k} for k,n in [('measure','Measure'),('before','FY 2025'),('after','FY 2026'),('change','Change (percentage points)')]+([('target','FY 2026 target')] if targets else [])]
    return panel(html.H2(title),html.P(intro),dcc.Graph(figure=fig,config={'displaylogo':False}),dash_table.DataTable(data=rows,columns=cols,style_table={'overflowX':'auto'},style_cell={'textAlign':'left','padding':'12px','whiteSpace':'normal','height':'auto'},style_header={'fontWeight':'bold','backgroundColor':'#eaf2f2'}),html.P(takeaway,className='notice'),html.A('Source: NYC Health + Hospitals, FY 2026 report',href=SOURCE,target='_blank'))

def further_questions():
    return panel(html.H2('Where are the gaps in the evidence?'),html.P('Citywide disease burden and neighborhood disparities need separate datasets. The current hospital-system snapshot cannot establish changes in diabetes, asthma, readmissions or mortality.'),html.P([html.A('NYC chronic disease data',href='https://a816-dohbesp.nyc.gov/IndicatorPublic/data-explorer/chronic-disease/',target='_blank'),' • ',html.A('NYC health data explorer',href='https://a816-dohbesp.nyc.gov/IndicatorPublic/data-explorer/',target='_blank'),' • ',html.A('CMS hospital quality data',href='https://data.cms.gov/provider-data/topics/hospitals/',target='_blank')]))

app.layout = html.Main([
    html.Header([html.Div('PUBLIC DATA / NEW YORK CITY', className='eyebrow'), html.H1('NYC HealthWatch'), html.P('Tracking Healthcare Through Policy and Data'), html.Div('FY 2022–2026  •  NYC Health + Hospitals', className='tag')]),
    html.Div([html.Strong('Interpretation note: '), 'Mamdani took office January 1, 2026. FY 2026 spans July 2025–June 2026 and mixes two administrations. Annual changes are not estimates of mayoral policy effects. This is a fixed report snapshot, not live data.'], className='notice'),
    dcc.Tabs(id='tabs', value='explore', children=[dcc.Tab(label='Explore indicators',value='explore'),dcc.Tab(label='Policy timeline',value='policy'),dcc.Tab(label='Data & methodology',value='method')]),
    html.Div(id='explore', children=[
        story_context(),
        appointment_panel(),
        reach_panel(),
        medical_panel('What happens when patients need emergency care?', 'An available appointment is only one part of access. Emergency care offers another perspective: how often do patients leave before being seen?', ['Emergency patients leaving without being seen'], 'The share fell from 3.7% to 3.3%, below the 4% target. This does not measure emergency waiting times or clinical outcomes.', {'Emergency patients leaving without being seen':4}),
        medical_panel('Can patients continue receiving the care they need?', 'Treatment does not end when patients leave the hospital. Follow-up after behavioral health discharge and HIV care retention measure continuity of care.', ['Behavioral health follow-up','HIV patients retained in care'], 'Follow-up reached 65.7% and HIV care retention reached 87.9%. These are care-process measures, not recovery or survival rates.'),
        medical_panel('Are mothers receiving mental health screening?', 'Screening during and after pregnancy can help identify patients who may need further assessment and support.', ['Prenatal depression screening','Postpartum depression screening'], 'Prenatal screening exceeded the 90% target; postpartum screening increased but remained below it. Screening does not establish a diagnosis or treatment outcome.', {'Prenatal depression screening':90,'Postpartum depression screening':90}),
        medical_panel('Can patients afford to access care?', 'Enrollment support is one way the public hospital system helps uninsured patients access services.', ['Uninsured patients enrolled in insurance or financial assistance'], 'The share rose from 83% to 86%. The decline in NYC Care enrollment should not be treated as a decline in overall coverage; the report also describes state insurance expansions.'),
        medical_panel('How do patients experience the care they receive?', 'Patient satisfaction captures a different dimension of healthcare quality from appointment access.', ['Outpatient satisfaction','Inpatient satisfaction','Post-acute care satisfaction'], 'Post-acute satisfaction rose from 68.5% to 72.3%; inpatient and outpatient satisfaction changed only slightly. Only two years are transcribed for these indicators.'),
        story_policy(),
        further_questions(),
        html.H2('Explore the evidence yourself'),
        panel(html.Div([html.Div([html.Label('Healthcare indicator'),dcc.Dropdown(id='metric', options=[{'label':m,'value':m} for m in DATA.metric.unique()],value='Adult medicine appointment availability',clearable=False)],className='control'),html.Div([html.Label('Fiscal year range'),dcc.RangeSlider(2022,2026,1,value=[2022,2026],marks={i:str(i) for i in range(2022,2027)},id='years')],className='control')],className='controls')),
        html.Div(id='kpis',className='kpis'),
        panel(html.H2('Historical trend'),dcc.Graph(id='trend',config={'displaylogo':False}),html.P(id='metric-note',className='muted')),
        panel(html.H2('FY 2025 → FY 2026 comparison'),html.P('Relative change across indicators; not a composite performance rating.',className='muted'),dcc.Graph(id='comparison',config={'displaylogo':False})),
        panel(html.H2('Underlying observations'),dash_table.DataTable(id='table',page_size=10,sort_action='native',style_table={'overflowX':'auto'},style_cell={'textAlign':'left','padding':'10px','whiteSpace':'normal','height':'auto'},style_header={'fontWeight':'bold','backgroundColor':'#eaf2f2'}),html.Button('Download selected data',id='download-button'),dcc.Download(id='download')),
        findings_panel(),
        panel(html.Div('IN SUMMARY',className='eyebrow'),html.H2('A shorter wait is a start, not the whole story.'),
            html.P('New Yorkers using the public hospital system had shorter reported appointment availability times in FY 2026. Adult medicine reached its 14-day target, while pediatrics remained above its 5-day target. Primary care reached more patients, and fewer emergency department patients left without being seen.'),
            html.P('Yet overall patient counts and NYC Care enrollment declined. The data do not tell us how many people tried and failed to book an appointment, or whether health outcomes improved across the city.'),
            html.H3('What should we track next?'),html.P('Monthly appointment availability and successful bookings, emergency care wait times, insurance access, and clinical outcomes by neighborhood. Compare equivalent periods before and after January 1, 2026, and distinguish policy announcements from implementation.'),
            html.P('Final takeaway: access improved on several reported measures, but the full effect of Mamdani’s administration remains undetermined. FY 2026 includes six months before his inauguration.',className='notice'),
            html.A('Read the original healthcare report',href=SOURCE,target='_blank'))
    ]),
    html.Div(id='policy',children=[panel(html.H2('Policy announcements in 2026'),html.P('Announcements document actions and intentions, not measured results.'),html.Div([html.Article([html.Div(r.date,className='eyebrow'),html.H3(r.title),html.P(r.description),html.A('Official announcement',href=r.source,target='_blank')],className='event') for r in POLICY.itertuples()]))]),
    html.Div(id='method',children=[panel(html.H2('Sources and methodology'),html.P('Annual reported values were transcribed from the FY 2026 Mayor’s Management Report, NYC Health + Hospitals chapter. Missing observations remain missing. Counts describe the municipal hospital system, not all NYC residents. Appointment availability measures the third next available new appointment, not the wait experienced by every patient.'),html.P('Percentage-point changes are used for rates in the KPI cards; relative changes in the comparison chart divide the change by FY 2025. Enrollment and utilization are not direct measures of affordability or health outcomes.'),html.P('To test changes after inauguration, obtain monthly observations, compare equivalent seasonal periods, and account for pre-existing trends, state and federal policies and reporting delays. This annual snapshot cannot support an interrupted time-series causal analysis.'),html.A('Official FY 2026 report',href=SOURCE,target='_blank'),html.Br(),html.A('NYC Open Data — agency performance indicators',href=OPEN,target='_blank'),html.Br(),html.A('Dynamic Mayor’s Management Report',href='https://dmmr.nyc.gov/',target='_blank'))]),
    html.Footer('NYC HealthWatch • Independent educational project • Source snapshot: FY 2026 report')
])

@app.callback(Output('explore','style'),Output('policy','style'),Output('method','style'),Input('tabs','value'))
def tabs(tab):
    return tuple({'display':'block' if tab==v else 'none'} for v in ['explore','policy','method'])

@app.callback(Output('kpis','children'),Output('trend','figure'),Output('metric-note','children'),Output('table','data'),Output('table','columns'),Input('metric','value'),Input('years','value'))
def explore(metric,years):
    d=DATA[(DATA.metric==metric)&DATA.year.between(*years)].sort_values('year')
    unit=d.unit.iloc[0]; valid=d.dropna(subset=['value']); first=valid.iloc[0] if len(valid) else None; last=valid.iloc[-1] if len(valid) else None
    delta='Not available'
    if len(valid)>1:
        change=last.value-first.value
        delta=f'{change:+,.1f} pp' if unit=='%' else f'{change:+,.0f}'+(' days' if unit=='days' else '')
    cards=[panel(html.Div(label,className='muted'),html.H2(value)) for label,value in [(f'FY {first.year}' if first is not None else 'First reported',fmt(first.value,unit) if first is not None else 'N/A'),(f'FY {last.year}' if last is not None else 'Last reported',fmt(last.value,unit) if last is not None else 'N/A'),('Change across selected years',delta)]]
    fig=go.Figure(go.Scatter(x=d.year,y=d.value,mode='lines+markers',line={'color':'#087e83','width':3},marker={'size':10},connectgaps=False,hovertemplate='FY %{x}<br>%{y:,.1f}<extra></extra>'))
    if years[1]==2026: fig.add_vrect(x0=2025.5,x1=2026.45,fillcolor='#e5ae54',opacity=.15,line_width=0,annotation_text='Mixed administration FY',annotation_position='top left')
    fig.update_layout(template='plotly_white',height=360,margin=dict(l=55,r=25,t=45,b=45),xaxis=dict(tickmode='array',tickvals=list(range(years[0],years[1]+1)),range=[years[0]-.45,years[1]+.45],title='Fiscal year'),yaxis_title=unit if unit!='%' else 'Percent',font=dict(color='#183b45'))
    table=d[['year','metric','value','unit']].copy(); table=table.astype(object).where(pd.notna(table),None)
    return cards,fig,d.note.iloc[0],table.to_dict('records'),[{'name':c.title(),'id':c} for c in table.columns]

@app.callback(Output('comparison','figure'),Input('metric','value'))
def comparison(metric):
    p=DATA.pivot(index='metric',columns='year',values='value').dropna(subset=[2025,2026]); p['change']=(p[2026]-p[2025])/p[2025]*100; p=p.sort_values('change')
    fig=go.Figure(go.Bar(y=p.index,x=p.change,orientation='h',marker_color=['#087e83' if m==metric else '#849da9' for m in p.index],customdata=p[[2025,2026]].values,hovertemplate='%{y}<br>FY25: %{customdata[0]:,.1f}<br>FY26: %{customdata[1]:,.1f}<br>Change: %{x:.1f}%<extra></extra>'))
    fig.update_layout(template='plotly_white',height=480,margin=dict(l=20,r=25,t=20,b=45),xaxis_title='Relative change (%)',font=dict(color='#183b45'),yaxis=dict(automargin=True)); fig.add_vline(x=0,line_color='#183b45'); return fig

@app.callback(Output('download','data'),Input('download-button','n_clicks'),Input('metric','value'),Input('years','value'),prevent_initial_call=True)
def download(n,metric,years):
    from dash import ctx, no_update
    if ctx.triggered_id!='download-button': return no_update
    d=DATA[(DATA.metric==metric)&DATA.year.between(*years)]
    return dcc.send_data_frame(d.to_csv,'healthwatch-selection.csv',index=False)

if __name__=='__main__':
    app.run(debug=False)
