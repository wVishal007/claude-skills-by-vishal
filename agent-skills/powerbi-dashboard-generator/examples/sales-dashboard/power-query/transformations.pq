// ===== SourceData =====
let
    Raw = Csv.Document(File.Contents(DataFolder & "\cleaned_data.csv"), [Delimiter = ",", Columns = 9, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars = true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Nulls, {
        {"Order ID", type text},
        {"Order Date", type date},
        {"Product ID", type text},
        {"Product Name", type text},
        {"Category", type text},
        {"Country", type text},
        {"Quantity", Int64.Type},
        {"Revenue", type number},
        {"Profit", type number}
    }, "en-US")
in
    Typed

// ===== Data =====
let
    Source = SourceData,
    Band0 = Table.AddColumn(Source, "Revenue Band", each if Record.Field(_, "Revenue") = null then null else Number.RoundDown(Record.Field(_, "Revenue") / 100) * 100, type number),
    Slim = Table.RemoveColumns(Band0, {"Product Name", "Category"})
in
    Slim

// ===== Dim Product =====
let
    Source = Table.SelectColumns(SourceData, {"Product ID", "Product Name", "Category"}),
    Unique = Table.Distinct(Source, {"Product ID"})
in
    Unique

// ===== Date =====
let
    Values = List.RemoveNulls(Table.Column(SourceData, "Order Date")),
    First = #date(Date.Year(List.Min(Values)), 1, 1),
    Last = #date(Date.Year(List.Max(Values)), 12, 31),
    Days = List.Dates(First, Duration.Days(Last - First) + 1, #duration(1, 0, 0, 0)),
    Base = Table.TransformColumnTypes(Table.FromList(Days, Splitter.SplitByNothing(), {"Date"}), {{"Date", type date}}),
    Year = Table.AddColumn(Base, "Year", each Date.Year([Date]), Int64.Type),
    MonthStart = Table.AddColumn(Year, "Month Start", each Date.StartOfMonth([Date]), type date)
in
    MonthStart
