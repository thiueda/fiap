# r_app.R
# -----------------------------------------------------------
# Estatísticas do projeto FarmTech (R) + "Ir além" (API clima)
# Requisitos:
# - Ler dados exportados do Python (CSV)
# - Calcular média, desvio padrão e estatísticas básicas
# - Salvar resumos em CSV
# - (Opcional) Consultar API meteorológica pública via R
# -----------------------------------------------------------

suppressWarnings({
  if (!requireNamespace("jsonlite", quietly = TRUE)) install.packages("jsonlite")
  if (!requireNamespace("httr", quietly = TRUE)) install.packages("httr")
  if (!requireNamespace("readr", quietly = TRUE)) install.packages("readr")
  if (!requireNamespace("dplyr", quietly = TRUE)) install.packages("dplyr")
})
library(jsonlite)
library(httr)
library(readr)
library(dplyr)

# -----------------------------------------------------------
# 1) Caminho do CSV (exportado do Python pelo menu "Exportar CSV")
# -----------------------------------------------------------
CSV_PATH <- "dados_farmtech.csv"

# -----------------------------------------------------------
# 2) Funções auxiliares
# -----------------------------------------------------------
safe_num <- function(x) suppressWarnings(as.numeric(x))
safe_mean <- function(x) mean(safe_num(x), na.rm = TRUE)
safe_sd   <- function(x) sd(safe_num(x),   na.rm = TRUE)
safe_min  <- function(x) suppressWarnings(min(safe_num(x), na.rm = TRUE))
safe_max  <- function(x) suppressWarnings(max(safe_num(x), na.rm = TRUE))

# -----------------------------------------------------------
# 3) Ler dados (ou criar exemplo se não existir)
# -----------------------------------------------------------
if (!file.exists(CSV_PATH)) {
  message("Arquivo '", CSV_PATH, "' não encontrado. Criando EXEMPLO para teste...")

  dados <- tibble::tibble(
    id = 1:4,
    cultura = c("cafe", "cafe", "milho", "milho"),
    forma = c("retangulo", "circulo", "retangulo", "triangulo"),
    area_m2 = c(1000, 785.4, 2500, 600),
    modo_insumo = c("ml_por_m", "l_por_ha", "l_por_ha", "ml_por_m"),
    produto = c("fosfato", "herbicida", "fungicida", "adubo"),
    taxa_ml_por_m = c(500, NA, NA, 300),
    num_ruas = c(10, NA, NA, 8),
    comp_por_rua_m = c(200, NA, NA, 100),
    metros_totais = c(2000, NA, NA, 800),
    taxa_l_por_ha = c(NA, 2, 1.5, NA),
    area_ha = c(NA, 0.07854, 0.25, NA),
    total_litros = c(1000, 0.15708, 0.375, 0.24)
  )

} else {
  message("Lendo dados de: ", CSV_PATH)
  dados <- readr::read_csv(CSV_PATH, show_col_types = FALSE)
}

message("Prévia dos dados:")
print(utils::head(dados, 10))

# -----------------------------------------------------------
# 4) Estatísticas por cultura
# -----------------------------------------------------------
resumo_por_cultura <-
  dados %>%
  group_by(cultura) %>%
  summarise(
    n_registros       = dplyr::n(),
    area_media_m2     = safe_mean(area_m2),
    area_sd_m2        = safe_sd(area_m2),
    area_min_m2       = safe_min(area_m2),
    area_max_m2       = safe_max(area_m2),
    total_litros_med  = safe_mean(total_litros),
    total_litros_sd   = safe_sd(total_litros),
    total_litros_min  = safe_min(total_litros),
    total_litros_max  = safe_max(total_litros),
    .groups = "drop"
  )

message("\n=== Estatísticas por cultura ===")
print(resumo_por_cultura)

# -----------------------------------------------------------
# 5) Estatísticas gerais
# -----------------------------------------------------------
resumo_geral <- tibble::tibble(
  n_total_registros   = nrow(dados),
  area_media_m2       = safe_mean(dados$area_m2),
  area_sd_m2          = safe_sd(dados$area_m2),
  area_min_m2         = safe_min(dados$area_m2),
  area_max_m2         = safe_max(dados$area_m2),
  total_litros_med    = safe_mean(dados$total_litros),
  total_litros_sd     = safe_sd(dados$total_litros),
  total_litros_min    = safe_min(dados$total_litros),
  total_litros_max    = safe_max(dados$total_litros)
)

message("\n=== Estatísticas gerais ===")
print(resumo_geral)

# -----------------------------------------------------------
# 6) Salvar resultados
# -----------------------------------------------------------
readr::write_csv(resumo_por_cultura, "resumo_por_cultura.csv")
readr::write_csv(resumo_geral, "resumo_geral.csv")
message("\nArquivos salvos: resumo_por_cultura.csv, resumo_geral.csv")

# -----------------------------------------------------------
# 7) (Opcional) IR ALÉM: API meteorológica (Open-Meteo, sem chave)
# -----------------------------------------------------------
consultar_clima <- TRUE  # coloque FALSE se não quiser consultar

if (consultar_clima) {
  LAT <- -23.55   # ajuste para a área da fazenda
  LON <- -46.63

  url <- paste0(
    "https://api.open-meteo.com/v1/forecast?",
    "latitude=", LAT,
    "&longitude=", LON,
    "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
  )

  message("\nConsultando clima (Open-Meteo)...")
  resp <- try(httr::GET(url), silent = TRUE)

  if (inherits(resp, "try-error")) {
    message("Falha ao consultar a API. Verifique sua conexão.")
  } else if (httr::status_code(resp) != 200) {
    message("API respondeu com status: ", httr::status_code(resp))
  } else {
    conteudo <- jsonlite::fromJSON(httr::content(resp, as = "text", encoding = "UTF-8"))
    if (!is.null(conteudo$current)) {
      cur <- conteudo$current
      mensagem <- paste0(
        "Local (lat=", LAT, ", lon=", LON, ")\n",
        "Temperatura: ", cur$temperature_2m, " °C\n",
        "Umidade: ", cur$relative_humidity_2m, " %\n",
        "Vento: ", cur$wind_speed_10m, " m/s\n"
      )
      message("\n=== Clima atual ===\n", mensagem)
    } else {
      message("Não foi possível obter dados 'current' do Open-Meteo.")
    }
  }
}

message("\nConcluído com sucesso ✅")
