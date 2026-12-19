from services.excel_client import open_excel_workbook


file_path = input(
    "Informe o caminho da planilha de reporting: "
).strip().strip('"')


with open_excel_workbook(
    file_path,
    read_only=True,
    visible=True
) as workbook:

    print("\nExcel conectado com sucesso!")

    home = workbook.Worksheets("Home")
    print("HOME localizada.")

    parameters = workbook.Worksheets("tbl_parameters")
    print("Parâmetros localizados.")

    query = workbook.Queries("bdd_export")
    print("Consulta localizada:", query.Name)

    raw_data = workbook.Worksheets(
        "MOP_FC_Raw_Data - RAW DAT"
    )

    raw_table = raw_data.ListObjects("bdd_export")
    print("Tabela RAW localizada:", raw_table.Name)

    filters = workbook.Worksheets("tbl_filter_values")

    filter_table = filters.ListObjects(
        "tbl_filter_values"
    )

    print("Tabela de filtros localizada.")
    print("Quantidade de linhas:", filter_table.ListRows.Count)

    support = workbook.Worksheets("TD_Support")

    pivots = support.PivotTables()

    print("Quantidade de tabelas dinâmicas:", pivots.Count)

    for index in range(1, pivots.Count + 1):
        pivot = pivots.Item(index)

        print("Tabela dinâmica:", pivot.Name)

    actuals = workbook.Worksheets("ACTUAL")
    print("ACTUALS localizada.")

print("\nTeste finalizado.")