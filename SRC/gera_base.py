from pathlib import Path
import numpy as np, pandas as pd, math, os
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.comments import Comment
from openpyxl.formatting.rule import ColorScaleRule

rng=np.random.default_rng(20261120)
dt=10.0
hours=24
t=np.arange(0,hours*3600+dt,dt); n=len(t)
D=2.2; L=3.5; weir=1.6; Vtot=math.pi*D**2/4*5.0
# states/arrays
P=np.zeros(n); hw=np.zeros(n); ho=np.zeros(n)
vg=np.zeros(n); vw=np.zeros(n); vo=np.zeros(n)
qin_w=np.zeros(n); qin_o=np.zeros(n); qin_g=np.zeros(n)
spP=np.full(n,1150.0); spw=np.full(n,1.547); spo=np.full(n,1.0)
scenario=np.array(['normal']*n,dtype=object)
# input scenarios, anchored in paper baseline volumetric rates
qin_w[:]=31.12; qin_o[:]=8.715; qin_g[:]=0.1936
# correlated feed variability
rw=np.cumsum(rng.normal(0,0.002,n)); ro=np.cumsum(rng.normal(0,0.0015,n))
qin_w*=np.clip(1+rw,0.88,1.15); qin_o*=np.clip(1+ro,0.88,1.15)

def seg(a,b,label): scenario[(t>=a*3600)&(t<b*3600)]=label
seg(0,2,'enchimento_partida')
seg(2,5,'operacao_estavel')
# pressure setpoint event
m=(t>=5*3600)&(t<8*3600); spP[m]=1350; scenario[m]='degrau_sp_pressao'
# oil level setpoint
m=(t>=8*3600)&(t<11*3600); spo[m]=1.2; scenario[m]='degrau_sp_nivel_oleo'
# water level low
m=(t>=11*3600)&(t<14*3600); spw[m]=0.9; scenario[m]='degrau_sp_interface_baixa'
# inlet surge
m=(t>=14*3600)&(t<17*3600); qin_w[m]*=1.45; qin_o[m]*=1.30; scenario[m]='aumento_vazao_entrada'
# inlet reduction
m=(t>=17*3600)&(t<19*3600); qin_w[m]*=0.65; qin_o[m]*=.72; scenario[m]='reducao_vazao_entrada'
# oscillatory slug-like feed
m=(t>=19*3600)&(t<22*3600); phase=2*np.pi*(t[m]-19*3600)/900
qin_w[m]*=(1+0.28*np.sin(phase)); qin_o[m]*=(1+0.20*np.sin(phase+0.7)); qin_g[m]*=(1+0.25*np.sin(phase+1.2)); scenario[m]='oscilacao_alimentacao'
seg(22,25,'recuperacao_estavel')
# Initialize as paper filling case
P[0]=500; hw[0]=0.25; ho[0]=0.05
# controller/filter states
Ip=Iw=Io=0.0
# gains tuned to stable synthetic trajectories, direction consistent with paper
for k in range(n-1):
    # incremental-ish PI; positive SP-P closes gas, positive SP-level closes liquid valve
    ep=spP[k]-P[k]; ew=spw[k]-hw[k]; eo=spo[k]-ho[k]
    Ip=np.clip(Ip+ep*dt/1800,-500,500); Iw=np.clip(Iw+ew*dt/500,-2,2); Io=np.clip(Io+eo*dt/800,-2,2)
    vg_cmd=np.clip(0.68-0.0028*ep-0.00055*Ip,0,1)
    vw_cmd=np.clip(0.19-0.55*ew-0.16*Iw,0,1)
    vo_cmd=np.clip(0.088-0.42*eo-0.14*Io,0,1)
    tau=40
    vg[k+1]=vg[k]+dt/tau*(vg_cmd-vg[k]); vw[k+1]=vw[k]+dt/tau*(vw_cmd-vw[k]); vo[k+1]=vo[k]+dt/tau*(vo_cmd-vo[k])
    # approximate outlet capacities; pressure head affects all outlets
    pr=max((P[k]-200)/950,0.03)
    qow=165.0*vw[k]*math.sqrt(pr)
    qoo=99.0*vo[k]*math.sqrt(pr)
    qog=0.285*vg[k]*math.sqrt(pr)
    # interface/water and oil receiver level dynamics, scaled effective cross-sectional areas
    Ahw=5.6; Aho=2.0
    dhw=(qin_w[k]-qow)/3600/Ahw
    # oil reaches weir only when total left level supports overflow; coupling during low interface
    oil_supply=qin_o[k]*np.clip((hw[k]+0.35)/1.55,0.10,1.0)
    dho=(oil_supply-qoo)/3600/Aho + 0.05*max(hw[k]-weir,0)
    hw[k+1]=np.clip(hw[k]+dt*dhw,0.10,1.72)
    ho[k+1]=np.clip(ho[k]+dt*dho,0.02,1.55)
    # gas pressure: gas balance + compression from changing liquid holdup; damped plant response
    compression=105*(max(hw[k+1]-hw[k],-0.03)+0.65*max(ho[k+1]-ho[k],-0.03))
    dP=(qin_g[k]-qog)*1.15 + compression - 0.00045*(P[k]-1150)
    P[k+1]=np.clip(P[k]+dt*dP,350,1800)
# reconstruct outlet flows
pr=np.maximum((P-200)/950,0.03)
qout_w=165.0*vw*np.sqrt(pr); qout_o=99*vo*np.sqrt(pr); qout_g=.285*vg*np.sqrt(pr)
# separation quality trends from conclusions: flow up worsens, water level up raises BS&W, lowers oil-in-water
flow_factor=(qin_w+qin_o)/(31.12+8.715)
bsw=0.35 + 0.75*(flow_factor-1) + 4.8*np.maximum(hw-1.2,0)**2 + 0.12*np.sin(2*np.pi*t/1800)
oiw=17.3 - 1.1*(hw-0.9) + 0.9*(flow_factor-1)
bsw=np.clip(bsw+rng.normal(0,.06,n),0.03,15)
oiw=np.clip(oiw+rng.normal(0,.08,n),12,22)
# instrument-like measurements/features
P_meas=P+rng.normal(0,1.8,n)
ho_meas=ho+rng.normal(0,.004,n)
# differential pressures: hydrostatic mixtures, kPa
rho_w=1000; rho_o=850; g=9.81
dp_bottom=(rho_w*hw+rho_o*np.maximum(ho,0))*g/1000 + rng.normal(0,.18,n)
dp_upper=rho_o*ho*g/1000+rng.normal(0,.12,n)
temp=318+1.8*np.sin(2*np.pi*t/(12*3600))+rng.normal(0,.12,n)
# label with tiny independent reference measurement noise; true state also retained
interface_ref=hw+rng.normal(0,.0025,n)
# Missingness/quality flags for realistic ML cleanup
quality=np.array(['OK']*n,dtype=object)
miss=rng.choice(np.arange(300,n-300),size=45,replace=False)
quality[miss]='SIMULATED_BAD_QUALITY'
# lagged variables useful for dynamic models

df=pd.DataFrame({
 'timestamp_s':t.astype(int),'time_h':t/3600,'scenario':scenario,
 'interface_true_m':hw,'interface_reference_m':interface_ref,
 'pressure_true_kPa':P,'pressure_measured_kPa':P_meas,
 'oil_level_true_m':ho,'oil_level_measured_m':ho_meas,
 'water_level_sp_m':spw,'oil_level_sp_m':spo,'pressure_sp_kPa':spP,
 'water_in_m3_h':qin_w,'oil_in_m3_h':qin_o,'gas_in_m3_h':qin_g,
 'water_out_m3_h':qout_w,'oil_out_m3_h':qout_o,'gas_out_m3_h':qout_g,
 'water_valve_pct':100*vw,'oil_valve_pct':100*vo,'gas_valve_pct':100*vg,
 'dp_bottom_kPa':dp_bottom,'dp_upper_kPa':dp_upper,'temperature_K':temp,
 'water_in_oil_pct':bsw,'oil_in_water_ppm':oiw,'quality_flag':quality
})
for col in ['pressure_measured_kPa','oil_level_measured_m','dp_bottom_kPa','dp_upper_kPa']:
    df[col+'_lag_60s']=df[col].shift(6)
    df[col+'_roc_60s']=(df[col]-df[col].shift(6))/60
# blank bad quality sensor cells to create realistic gaps, target retained
for c in ['pressure_measured_kPa','oil_level_measured_m','dp_bottom_kPa','dp_upper_kPa']:
    df.loc[miss,c]=np.nan
# Pasta de saída: raiz do projeto / dados
# Estrutura esperada: SoftSensor_Interface_Separador/SRC/create_separator_dataset.py
PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / 'dados'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

csv = OUTPUT_DIR / 'base_sintetica_separador_trifasico.csv'
df.to_csv(csv, index=False, float_format='%.6f', encoding='utf-8-sig')

xlsx = OUTPUT_DIR / 'base_sintetica_separador_trifasico.xlsx'
wb=Workbook(); ws=wb.active; ws.title='Serie_Temporal'
headers=list(df.columns); ws.append(headers)
for row in df.itertuples(index=False,name=None): ws.append(list(row))
# style
navy='17365D'; blue='D9EAF7'; green='E2F0D9'; gray='D9E1F2'; orange='FCE4D6'; purple='E4DFEC'
for cell in ws[1]:
    cell.fill=PatternFill('solid',fgColor=navy); cell.font=Font(color='FFFFFF',bold=True); cell.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
ws.freeze_panes='D2'; ws.sheet_view.showGridLines=False; ws.auto_filter.ref=ws.dimensions
for i,h in enumerate(headers,1):
    ws.column_dimensions[ws.cell(1,i).column_letter].width=min(max(len(h)+2,13),24)
    if 'interface' in h: ws.cell(1,i).fill=PatternFill('solid',fgColor='008C95')
    elif '_sp_' in h or h.endswith('_sp_m'): ws.cell(1,i).fill=PatternFill('solid',fgColor='7030A0')
for row in ws.iter_rows(min_row=2):
    for c in row: c.font=Font(size=9,color='008000' if c.column not in [1,2] else '666666')
for col in range(1,len(headers)+1):
    fmt='0.0000'
    if headers[col-1].endswith('_pct'): fmt='0.00'
    if headers[col-1]=='timestamp_s': fmt='0'
    for c in ws.iter_cols(min_col=col,max_col=col,min_row=2,max_row=ws.max_row): c[0].number_format=fmt
# Documentation sheet
md=wb.create_sheet('README')
readme=[
('Base sintética para soft sensor da interface água-óleo',''),
('Objetivo','Treinar e avaliar modelos de inferência da interface em separador gravitacional trifásico.'),
('Amostragem',f'{dt:.0f} s; duração {hours} h; {n} linhas.'),
('Alvo recomendado','interface_reference_m. interface_true_m é o estado sem ruído, útil para benchmarking.'),
('Divisão temporal sugerida','Treino 0-16 h; validação 16-20 h; teste 20-24 h. Não embaralhar aleatoriamente.'),
('Variáveis preditoras principais','pressão, nível de óleo, vazões, posições das válvulas, setpoints, DP inferior/superior, temperatura e defasagens.'),
('Fundamentação','Balanço de massa por fase; pressão por balanço de gás; saída dependente de abertura e raiz da diferença de pressão; controle PI; tendências de eficiência descritas no artigo.'),
('Limitação essencial','Dados sintéticos physics-informed e calibrados qualitativamente. Não substituem identificação com dados reais da unidade nem reproduzem exatamente o simulador dos autores.'),
('Cenários','partida, regime estável, degrau de pressão, degrau de nível de óleo, redução da interface, aumento/redução de vazão, alimentação oscilatória e recuperação.'),
('Geometria de referência','Separador horizontal: diâmetro 2,2 m; comprimento 5 m; vertedouro 1,6 m; entrada a 3,5 m.'),
('Condição-base','P=1150 kPa; interface=1,547 m; nível de óleo=1,0 m; entradas: água 31,12, óleo 8,715 e gás 0,1936 m³/h.'),
('Fonte','https://doi.org/10.1021/acsomega.2c08267'),
]
for r in readme: md.append(r)
md.column_dimensions['A'].width=32; md.column_dimensions['B'].width=110; md.sheet_view.showGridLines=False
md['A1'].font=Font(size=16,bold=True,color='FFFFFF'); md['A1'].fill=PatternFill('solid',fgColor=navy); md.merge_cells('A1:B1')
for r in range(2,md.max_row+1):
    md.cell(r,1).font=Font(bold=True,color=navy); md.cell(r,1).fill=PatternFill('solid',fgColor=blue)
    md.cell(r,2).alignment=Alignment(wrap_text=True,vertical='top')
    md.row_dimensions[r].height=38
# Data dictionary
DD=wb.create_sheet('Dicionario'); DD.append(['Variável','Unidade','Papel','Descrição'])
desc=[]
for h in headers:
    unit='-'
    for suf,u in [('_m3_h','m³/h'),('_kPa','kPa'),('_m','m'),('_pct','%'),('_ppm','ppm'),('_K','K'),('_h','h'),('_s','s')]:
        if h.endswith(suf) or suf in h: unit=u; break
    role='entrada'
    if h in ['interface_true_m','interface_reference_m']: role='alvo'
    elif '_sp_' in h or h.endswith('_sp_m'): role='controle'
    elif h in ['scenario','quality_flag','timestamp_s','time_h']: role='metadado'
    txt=h.replace('_',' ')
    DD.append([h,unit,role,txt])
for c in DD[1]: c.fill=PatternFill('solid',fgColor=navy); c.font=Font(color='FFFFFF',bold=True)
DD.freeze_panes='A2'; DD.sheet_view.showGridLines=False
for col,w in {'A':34,'B':12,'C':15,'D':55}.items(): DD.column_dimensions[col].width=w
# Charts sheet
ch=wb.create_sheet('Graficos'); ch.sheet_view.showGridLines=False
ch['A1']='Visão geral da série temporal'; ch['A1'].font=Font(size=16,bold=True,color=navy)
# chart sampled through all rows; Excel handles
for idx,(title,cols,anchor) in enumerate([
('Interface e setpoint',['interface_reference_m','water_level_sp_m'],'A3'),
('Pressão e setpoint',['pressure_measured_kPa','pressure_sp_kPa'],'A20'),
('Abertura das válvulas',['water_valve_pct','oil_valve_pct','gas_valve_pct'],'J3'),
('Vazões de entrada',['water_in_m3_h','oil_in_m3_h'],'J20')]):
    chart=LineChart(); chart.title=title; chart.y_axis.title='Valor'; chart.x_axis.title='tempo (h)'; chart.height=8; chart.width=15
    for name in cols:
        ci=headers.index(name)+1; chart.add_data(Reference(ws,min_col=ci,min_row=1,max_row=n+1),titles_from_data=True)
    chart.set_categories(Reference(ws,min_col=headers.index('time_h')+1,min_row=2,max_row=n+1)); ch.add_chart(chart,anchor)
# assumptions
ass=wb.create_sheet('Parametros_Modelo'); ass.append(['Parâmetro','Valor','Unidade','Origem/observação'])
params=[('passo temporal',dt,'s','Escolha para base ML'),('duração',hours,'h','Cobre múltiplos cenários'),('diâmetro',D,'m','Artigo'),('comprimento',5,'m','Artigo'),('distância entrada-vertedouro',L,'m','Artigo'),('altura vertedouro',weir,'m','Artigo'),('pressão downstream',200,'kPa','Artigo'),('Cv óleo',52.8215,'-','Artigo'),('Cv água',57.3018,'-','Artigo'),('Cv gás',0.3924,'-','Artigo')]
for r in params: ass.append(r)
for c in ass[1]: c.fill=PatternFill('solid',fgColor=navy); c.font=Font(color='FFFFFF',bold=True)
ass.column_dimensions['A'].width=33; ass.column_dimensions['B'].width=16; ass.column_dimensions['C'].width=14; ass.column_dimensions['D'].width=55; ass.sheet_view.showGridLines=False
wb.calculation.fullCalcOnLoad=True; wb.calculation.forceFullCalc=True; wb.calculation.calcMode='auto'
wb.save(xlsx)
print('\nBase sintética gerada com sucesso.')
print(f'CSV salvo em:   {csv.resolve()}')
print(f'Excel salvo em: {xlsx.resolve()}')
print(f'Quantidade de registros: {len(df):,}')
print('\nResumo dos estados simulados:')
print(df[['interface_true_m','pressure_true_kPa','oil_level_true_m']].describe().to_string())
