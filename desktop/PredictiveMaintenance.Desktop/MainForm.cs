using System.Data;
using System.Text.Json;
namespace PredictiveMaintenance.Desktop;

public sealed class MainForm : Form
{
    private readonly HttpClient _http = new();
    private readonly DataGridView _grid = new();
    private readonly Label _status = new();
    private readonly string _api = Environment.GetEnvironmentVariable("PM_API_BASE_URL") ?? "http://127.0.0.1:8000";

    public MainForm()
    {
        Text = "Predictive Maintenance | Equipment Console"; Width = 1100; Height = 680; MinimumSize = new Size(850, 500);
        BackColor = Color.FromArgb(245,247,251);
        var header = new Panel { Dock=DockStyle.Top, Height=90, BackColor=Color.FromArgb(16,28,51), Padding=new Padding(22) };
        header.Controls.Add(new Label { Text="Equipment Operations", ForeColor=Color.White, Font=new Font("Segoe UI",19,FontStyle.Bold), AutoSize=true, Location=new Point(20,12) });
        _status.Text="Connecting to " + _api; _status.ForeColor=Color.Gainsboro; _status.AutoSize=true; _status.Location=new Point(23,52); header.Controls.Add(_status);
        var refresh = new Button { Text="Refresh equipment", Dock=DockStyle.Top, Height=42 };
        refresh.Click += async (_,_) => await LoadAssetsAsync();
        _grid.Dock=DockStyle.Fill; _grid.ReadOnly=true; _grid.AllowUserToAddRows=false; _grid.AutoSizeColumnsMode=DataGridViewAutoSizeColumnsMode.Fill;
        _grid.BackgroundColor=Color.White; _grid.BorderStyle=BorderStyle.None; _grid.RowHeadersVisible=false; _grid.SelectionMode=DataGridViewSelectionMode.FullRowSelect;
        Controls.Add(_grid); Controls.Add(refresh); Controls.Add(header);
        Shown += async (_,_) => await LoadAssetsAsync();
    }

    private async Task LoadAssetsAsync()
    {
        try
        {
            var json = await _http.GetStringAsync(_api.TrimEnd('/') + "/api/assets");
            using var document = JsonDocument.Parse(json);
            var table = new DataTable();
            if (document.RootElement.GetArrayLength() > 0)
            {
                foreach (var property in document.RootElement[0].EnumerateObject()) table.Columns.Add(property.Name);
                foreach (var asset in document.RootElement.EnumerateArray())
                {
                    var row = table.NewRow();
                    foreach (var property in asset.EnumerateObject()) row[property.Name] = property.Value.ToString();
                    table.Rows.Add(row);
                }
            }
            _grid.DataSource=table; _status.Text="Connected - " + table.Rows.Count + " assets loaded";
        }
        catch (Exception ex)
        {
            _status.Text="API unavailable: " + ex.Message;
            MessageBox.Show("Start the Python API, then refresh.\n\n" + ex.Message, "Connection error", MessageBoxButtons.OK, MessageBoxIcon.Warning);
        }
    }
    protected override void Dispose(bool disposing)
    {
        if (disposing) _http.Dispose();
        base.Dispose(disposing);
    }
}
