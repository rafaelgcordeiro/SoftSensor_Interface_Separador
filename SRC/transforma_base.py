"""Transforma a base sintética e gera arquivos CSV e Excel simplificados."""
from pathlib import Path
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# ---------- Configurações ----------
ALTURA_INTERFACE_100_PCT_M = 1.72
FREQUENCIA_REAMOSTRAGEM = "1min"
MINIMO_AMOSTRAS_POR_MINUTO = 5
DATA_INICIAL_SIMULACAO = pd.Timestamp("2026-01-01 00:00:00")

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "dados"
DATA_DIR.mkdir(parents=True, exist_ok=True)

INPUT_PATH = DATA_DIR / "base_sintetica_separador_trifasico.csv"
CSV_OUTPUT_PATH = DATA_DIR / "base_sintetica_separador_trifasico_transformada.csv"
XLSX_OUTPUT_PATH = DATA_DIR / "base_sintetica_separador_trifasico_transformada.xlsx"


def calcular_moda(serie):
    valores = serie.dropna()
    if valores.empty:
        return np.nan
    moda = valores.mode()
    return valores.iloc[-1] if moda.empty else moda.iloc[0]


def definir_conjunto_temporal(tempo_horas):
    if tempo_horas < 16:
        return "treino"
    if tempo_horas < 20:
        return "validacao"
    return "teste"


def validar_colunas(dataframe, obrigatorias):
    ausentes = [c for c in obrigatorias if c not in dataframe.columns]
    if ausentes:
        raise ValueError("Colunas obrigatórias ausentes: " + ", ".join(ausentes))


def ajustar_larguras(ws, limite=32):
    for coluna in ws.columns:
        letra = get_column_letter(coluna[0].column)
        maior = max(len(str(c.value)) if c.value is not None else 0 for c in coluna)
        ws.column_dimensions[letra].width = min(max(maior + 2, 12), limite)


def formatar_cabecalho(ws, cor="17365D"):
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor=cor)
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False
    ws.auto_filter.ref = ws.dimensions


# ---------- Leitura e validação ----------
if not INPUT_PATH.exists():
    raise FileNotFoundError(f"Base original não encontrada: {INPUT_PATH}")

df = pd.read_csv(INPUT_PATH, encoding="utf-8-sig")

obrigatorias = [
    "timestamp_s", "time_h", "scenario", "interface_reference_m",
    "pressure_measured_kPa", "oil_level_measured_m",
    "water_in_m3_h", "oil_in_m3_h", "gas_in_m3_h",
    "water_valve_pct", "oil_valve_pct", "gas_valve_pct",
    "dp_bottom_kPa", "dp_upper_kPa", "temperature_K", "quality_flag",
]
validar_colunas(df, obrigatorias)

df = df.sort_values("timestamp_s").reset_index(drop=True)
if df["timestamp_s"].duplicated().any():
    raise ValueError("Há timestamps duplicados na base original.")

# ---------- Alvo em porcentagem ----------
df["nivel_interface_pct"] = (
    df["interface_reference_m"] / ALTURA_INTERFACE_100_PCT_M * 100
).clip(0, 100)

if "water_level_sp_m" in df.columns:
    df["setpoint_interface_pct"] = (
        df["water_level_sp_m"] / ALTURA_INTERFACE_100_PCT_M * 100
    ).clip(0, 100)

# ---------- Seleção e qualidade ----------
selecionadas = [
    "timestamp_s", "time_h", "scenario", "quality_flag",
    "nivel_interface_pct", "setpoint_interface_pct",
    "pressure_measured_kPa", "oil_level_measured_m",
    "dp_bottom_kPa", "dp_upper_kPa", "temperature_K",
    "water_in_m3_h", "oil_in_m3_h", "gas_in_m3_h",
    "water_valve_pct", "oil_valve_pct", "gas_valve_pct",
]
selecionadas = [c for c in selecionadas if c in df.columns]
df = df[selecionadas].copy()

linhas_originais = len(df)
df = df.loc[df["quality_flag"].eq("OK")].copy()
linhas_removidas_qualidade = linhas_originais - len(df)

# ---------- Reamostragem para 1 minuto ----------
df["data_hora"] = DATA_INICIAL_SIMULACAO + pd.to_timedelta(df["timestamp_s"], unit="s")
df = df.set_index("data_hora")

colunas_media = [
    "nivel_interface_pct", "pressure_measured_kPa", "oil_level_measured_m",
    "dp_bottom_kPa", "dp_upper_kPa", "temperature_K",
    "water_in_m3_h", "oil_in_m3_h", "gas_in_m3_h",
    "water_valve_pct", "oil_valve_pct", "gas_valve_pct",
]

partes = [
    df[colunas_media].resample(FREQUENCIA_REAMOSTRAGEM).mean(),
    df["scenario"].resample(FREQUENCIA_REAMOSTRAGEM).apply(calcular_moda).rename("scenario"),
    df["nivel_interface_pct"].resample(FREQUENCIA_REAMOSTRAGEM).count().rename("n_amostras_minuto"),
]

df_t = pd.concat(partes, axis=1)
if "setpoint_interface_pct" in df.columns:
    df_t["setpoint_interface_pct"] = df["setpoint_interface_pct"].resample(FREQUENCIA_REAMOSTRAGEM).last()

df_t = df_t.loc[df_t["n_amostras_minuto"] >= MINIMO_AMOSTRAS_POR_MINUTO].copy()
df_t = df_t.dropna(subset=colunas_media).reset_index()

# ---------- Tempo, divisão e nomes ----------
df_t["timestamp_s"] = (df_t["data_hora"] - DATA_INICIAL_SIMULACAO).dt.total_seconds().astype(int)
df_t["time_h"] = df_t["timestamp_s"] / 3600
df_t["conjunto"] = df_t["time_h"].apply(definir_conjunto_temporal)
df_t.insert(0, "id_amostra", np.arange(1, len(df_t) + 1))

renomear = {
    "data_hora": "data_hora_simulada", "time_h": "tempo_h", "scenario": "cenario",
    "pressure_measured_kPa": "pressao_kpa", "oil_level_measured_m": "nivel_oleo_m",
    "dp_bottom_kPa": "dp_inferior_kpa", "dp_upper_kPa": "dp_superior_kpa",
    "temperature_K": "temperatura_k", "water_in_m3_h": "vazao_agua_entrada_m3_h",
    "oil_in_m3_h": "vazao_oleo_entrada_m3_h", "gas_in_m3_h": "vazao_gas_entrada_m3_h",
    "water_valve_pct": "valvula_agua_pct", "oil_valve_pct": "valvula_oleo_pct",
    "gas_valve_pct": "valvula_gas_pct",
}
df_t = df_t.rename(columns=renomear)

colunas_finais = [
    "id_amostra", "data_hora_simulada", "timestamp_s", "tempo_h", "cenario", "conjunto",
    "n_amostras_minuto", "nivel_interface_pct", "pressao_kpa", "nivel_oleo_m",
    "dp_inferior_kpa", "dp_superior_kpa", "temperatura_k",
    "vazao_agua_entrada_m3_h", "vazao_oleo_entrada_m3_h", "vazao_gas_entrada_m3_h",
    "valvula_agua_pct", "valvula_oleo_pct", "valvula_gas_pct",
]
if "setpoint_interface_pct" in df_t.columns:
    colunas_finais.append("setpoint_interface_pct")
df_t = df_t[colunas_finais].copy()

# ---------- Arredondamento e validações ----------
for coluna, casas in {
    "tempo_h": 4, "nivel_interface_pct": 3, "setpoint_interface_pct": 3,
    "pressao_kpa": 3, "nivel_oleo_m": 4, "dp_inferior_kpa": 4,
    "dp_superior_kpa": 4, "temperatura_k": 3,
    "vazao_agua_entrada_m3_h": 4, "vazao_oleo_entrada_m3_h": 4,
    "vazao_gas_entrada_m3_h": 6, "valvula_agua_pct": 3,
    "valvula_oleo_pct": 3, "valvula_gas_pct": 3,
}.items():
    if coluna in df_t.columns:
        df_t[coluna] = df_t[coluna].round(casas)

if df_t.empty or df_t.isna().any().any():
    raise ValueError("A base transformada está vazia ou contém valores ausentes.")
if not df_t["nivel_interface_pct"].between(0, 100).all():
    raise ValueError("O alvo possui valores fora da faixa de 0 a 100%.")

# ---------- CSV ----------
df_t.to_csv(CSV_OUTPUT_PATH, index=False, encoding="utf-8-sig", float_format="%.6f")

# ---------- Excel ----------
wb = Workbook()
ws = wb.active
ws.title = "Base_Transformada"
ws.append(list(df_t.columns))
for row in df_t.itertuples(index=False, name=None):
    ws.append(list(row))
formatar_cabecalho(ws)
ajustar_larguras(ws)

# Formatos numéricos
for cell in ws["B"][1:]:
    cell.number_format = "dd/mm/yyyy hh:mm"
for nome in ["nivel_interface_pct", "setpoint_interface_pct", "valvula_agua_pct", "valvula_oleo_pct", "valvula_gas_pct"]:
    if nome in df_t.columns:
        indice = df_t.columns.get_loc(nome) + 1
        for cell in ws.iter_cols(min_col=indice, max_col=indice, min_row=2, max_row=ws.max_row):
            cell[0].number_format = '0.000"%"'

# Dicionário de dados
dicionario = {
    "id_amostra": ("-", "Metadado", "Identificador sequencial."),
    "data_hora_simulada": ("data/hora", "Metadado", "Data fictícia usada para organizar a série temporal."),
    "timestamp_s": ("s", "Metadado", "Segundos desde o início da simulação."),
    "tempo_h": ("h", "Metadado", "Tempo desde o início da simulação."),
    "cenario": ("-", "Metadado", "Condição operacional simulada."),
    "conjunto": ("-", "Metadado", "Treino, validação ou teste."),
    "n_amostras_minuto": ("amostras", "Qualidade", "Quantidade de amostras de 10 s usadas na média do minuto."),
    "nivel_interface_pct": ("%", "Alvo", "Nível percentual de água; 0% = sem água e 100% = 1,72 m."),
    "pressao_kpa": ("kPa", "Entrada", "Pressão medida do separador."),
    "nivel_oleo_m": ("m", "Entrada", "Nível de óleo medido."),
    "dp_inferior_kpa": ("kPa", "Entrada", "Pressão diferencial inferior."),
    "dp_superior_kpa": ("kPa", "Entrada", "Pressão diferencial superior."),
    "temperatura_k": ("K", "Entrada", "Temperatura simulada."),
    "vazao_agua_entrada_m3_h": ("m³/h", "Entrada", "Vazão de água na entrada."),
    "vazao_oleo_entrada_m3_h": ("m³/h", "Entrada", "Vazão de óleo na entrada."),
    "vazao_gas_entrada_m3_h": ("m³/h", "Entrada", "Vazão de gás na entrada."),
    "valvula_agua_pct": ("%", "Entrada", "Abertura da válvula de água."),
    "valvula_oleo_pct": ("%", "Entrada", "Abertura da válvula de óleo."),
    "valvula_gas_pct": ("%", "Entrada", "Abertura da válvula de gás."),
    "setpoint_interface_pct": ("%", "Análise", "Setpoint convertido para porcentagem; não recomendado no primeiro treinamento."),
}
wd = wb.create_sheet("Dicionario")
wd.append(["Variável", "Unidade", "Papel", "Descrição"])
for coluna in df_t.columns:
    unidade, papel, descricao = dicionario.get(coluna, ("-", "-", coluna))
    wd.append([coluna, unidade, papel, descricao])
formatar_cabecalho(wd)
ajustar_larguras(wd, limite=70)

# Resumo
wr = wb.create_sheet("Resumo")
wr.append(["Item", "Valor"])
resumo = [
    ("Arquivo de origem", INPUT_PATH.name),
    ("Registros originais", linhas_originais),
    ("Registros removidos por baixa qualidade", linhas_removidas_qualidade),
    ("Registros transformados", len(df_t)),
    ("Frequência", FREQUENCIA_REAMOSTRAGEM),
    ("Referência de 100%", f"{ALTURA_INTERFACE_100_PCT_M} m"),
    ("Registros de treino", int((df_t["conjunto"] == "treino").sum())),
    ("Registros de validação", int((df_t["conjunto"] == "validacao").sum())),
    ("Registros de teste", int((df_t["conjunto"] == "teste").sum())),
    ("Alvo mínimo", float(df_t["nivel_interface_pct"].min())),
    ("Alvo médio", float(df_t["nivel_interface_pct"].mean())),
    ("Alvo máximo", float(df_t["nivel_interface_pct"].max())),
]
for item in resumo:
    wr.append(item)
formatar_cabecalho(wr)
ajustar_larguras(wr, limite=55)

# Gráfico da interface
wg = wb.create_sheet("Grafico_Interface")
wg.sheet_view.showGridLines = False
wg["A1"] = "Interface água-óleo transformada"
wg["A1"].font = Font(size=16, bold=True, color="17365D")
chart = LineChart()
chart.title = "Nível da interface ao longo do tempo"
chart.y_axis.title = "Nível de água (%)"
chart.x_axis.title = "Tempo (h)"
chart.height = 11
chart.width = 22
alvo_col = df_t.columns.get_loc("nivel_interface_pct") + 1
tempo_col = df_t.columns.get_loc("tempo_h") + 1
chart.add_data(Reference(ws, min_col=alvo_col, min_row=1, max_row=ws.max_row), titles_from_data=True)
chart.set_categories(Reference(ws, min_col=tempo_col, min_row=2, max_row=ws.max_row))
wg.add_chart(chart, "A3")

wb.calculation.fullCalcOnLoad = True
wb.calculation.forceFullCalc = True
wb.calculation.calcMode = "auto"
wb.save(XLSX_OUTPUT_PATH)

print("Transformação concluída.")
print(f"CSV:   {CSV_OUTPUT_PATH.resolve()}")
print(f"Excel: {XLSX_OUTPUT_PATH.resolve()}")
print(f"Registros: {len(df_t):,}")
