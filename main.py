"""
Script Principal - Execução do Pipeline
"""
from config.settings import (
    EMAIL, SENHA, BASE_URL, LOGIN_ENDPOINT,
    LOJA_IDS, DATA_INICIO, DATA_FIM,
    MAX_WORKERS, TIMEOUT
)
from src.pipeline import executar_pipeline


def main():
    """Executa o pipeline de extração."""
    print("=" * 60)
    print("Pipeline de Extração de Dados com Calamine")
    print("=" * 60)

    # Executar pipeline
    df_resultado = executar_pipeline(
        email=EMAIL,
        senha=SENHA,
        base_url=BASE_URL,
        login_endpoint=LOGIN_ENDPOINT,
        loja_ids=LOJA_IDS,
        data_inicio=DATA_INICIO,
        data_fim=DATA_FIM,
        max_workers=MAX_WORKERS,
        timeout=TIMEOUT
    )

    # Exibir resultado
    if not df_resultado.empty:
        print("\n" + "=" * 60)
        print("RESULTADO FINAL")
        print("=" * 60)
        print(f"Total de registros: {len(df_resultado)}")
        print(f"Colunas: {list(df_resultado.columns)}")
        print("\nPrimeiras linhas:")
        print(df_resultado.head())

        # Salvar resultado (opcional)
        output_file = "data/resultado_consolidado.xlsx"
        df_resultado.to_excel(output_file, index=False, engine='openpyxl')
        print(f"\nDados salvos em: {output_file}")
    else:
        print("\n[ERRO] Nenhum dado foi extraído!")


if __name__ == "__main__":
    main()
