// ===== SourceData =====
let
    Raw = Csv.Document(File.Contents(DataFolder & "\cleaned_data.csv"), [Delimiter = ",", Columns = 8, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars = true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Nulls, {
        {"Employee ID", Int64.Type},
        {"Hire Date", type date},
        {"Department", type text},
        {"Gender", type text},
        {"Age", Int64.Type},
        {"Salary", Int64.Type},
        {"Performance Rating", Int64.Type},
        {"Attrition", type text}
    }, "en-US")
in
    Typed

// ===== Data =====
let
    Source = SourceData,
    Band0 = Table.AddColumn(Source, "Age Band", each if Record.Field(_, "Age") = null then null else Number.RoundDown(Record.Field(_, "Age") / 5) * 5, type number),
    Band1 = Table.AddColumn(Band0, "Salary Band", each if Record.Field(_, "Salary") = null then null else Number.RoundDown(Record.Field(_, "Salary") / 20000) * 20000, type number)
in
    Band1

// ===== Date =====
let
    Values = List.RemoveNulls(Table.Column(SourceData, "Hire Date")),
    First = #date(Date.Year(List.Min(Values)), 1, 1),
    Last = #date(Date.Year(List.Max(Values)), 12, 31),
    Days = List.Dates(First, Duration.Days(Last - First) + 1, #duration(1, 0, 0, 0)),
    Base = Table.TransformColumnTypes(Table.FromList(Days, Splitter.SplitByNothing(), {"Date"}), {{"Date", type date}}),
    Year = Table.AddColumn(Base, "Year", each Date.Year([Date]), Int64.Type),
    MonthStart = Table.AddColumn(Year, "Month Start", each Date.StartOfMonth([Date]), type date)
in
    MonthStart
