from Managers.TkinterManagers import TkinterManager
from pages.add_income import AddIncomePage

app = TkinterManager()
app.set_title("Daily Income Tracker")
app.configure_window(
    width=960,
    height=640,
    min_width=800,
    min_height=520,
)

sidebar = app.add_frame(bg="#F1F3F5", width=180, row=0, column=0, sticky="ns")
content = app.add_frame(bg="#FFFFFF", row=0, column=1, sticky="nsew")
add_income_page = AddIncomePage(content)
add_income_page.grid(row=0, column=0, sticky="nsew")
app.set_row_weight(0, 1, parent=content)
app.set_column_weight(0, 1, parent=content)

app.add_label("收入记录器", parent=sidebar, row=0, column=0)
app.add_button("概览", command=lambda: print("概览"), parent=sidebar, row=1, column=0)
app.add_button(
    "添加收入", command=add_income_page.tkraise, parent=sidebar, row=2, column=0
)


app.set_row_weight(0, 1)
app.set_column_weight(1, 1)

app.run()
