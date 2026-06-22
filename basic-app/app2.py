from shiny import App, render, ui
import numpy as np
import matplotlib.pyplot as plt
from shinywidgets import output_widget, render_widget
import plotly.express as px

app_ui = ui.page_fluid(
    ui.panel_title("Choose your bins, then it's random"),
    ui.input_slider("bins", "No. of bins", min = 1, max = 100, value = 25),
    output_widget("dist_plot")
)

def server(input, output, session):
    @render_widget
    def dist_plot():
        n = input.bins()
        y = np.random.rand(n)
        fig, ax = plt.subplots()
        ax.bar(range(n), y)
        ax.set_xlabel("Bin")
        ax.set_ylabel("Random Value")
        ax.set_title(f"Random Distribution with {n} Bins")
        return fig

app = App(app_ui, server)
