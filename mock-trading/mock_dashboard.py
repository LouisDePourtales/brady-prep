# build mock dashboard for testing

from data import make_trades
from matplotlib import pyplot as plt
import matplotlib
import pandas as pd

from shiny import App, render, ui
import numpy as np
import matplotlib.pyplot as plt
from shinywidgets import output_widget, render_widget
import plotly.express as px

trade_data = make_trades(n = 50, seed = 42)

strategies = sorted(trade_data['strategy'].unique().tolist())

app_ui = ui.page_fluid(
    ui.panel_title("Mock Trading Dashboard"),
    ui.input_checkbox_group("strategies", 
                            "Strategies", 
                            choices=strategies + ['Mean'],
                            selected=strategies),
    
    output_widget('pnl_plot')
)


def server(input, output, session):

    @render_widget
    def pnl_plot():

        selected = list(input.strategies())
        mean_selected = "Mean" in selected
        pure_chosen = [s for s in selected if s != 'Mean']

        df = trade_data[trade_data["strategy"].isin(pure_chosen)].sort_values('timestamp').copy()
        df['cum_pnl'] = df.groupby('strategy')['total_pnl'].cumsum()
        fig =  px.line(df, x = 'timestamp', y = 'cum_pnl', color = 'strategy')

        if mean_selected:
            all = trade_data[trade_data['strategy'].isin(pure_chosen)].sort_values('timestamp').copy()
            all['cum_pnl'] = all.groupby('strategy')['total_pnl'].cumsum()
            wide = (all.pivot_table(index = 'timestamp', columns = 'strategy', values = 'cum_pnl', aggfunc = 'last').sort_index().ffill().fillna(0))
            mean_line = wide.mean(axis = 1)
            fig.add_scatter(x = mean_line.index, y = mean_line.values, mode = 'lines', name = 'Mean')
        return fig
    


app = App(app_ui, server)