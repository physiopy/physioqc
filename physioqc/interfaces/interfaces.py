import os

import pandas as pd

from ..metrics.multimodal import peak_amplitude, peak_detection, peak_distance
from ..metrics.utils import has_peaks


def generate_figures(figures, data, outdir):
    """
    Generates all the figure needed to populate the visual report.
    Save the figures in the 'figures' folder

    Parameters
    ----------
    figures : dictionary
        A list of functions to run to generate all the figures.
    data : np.array or peakdet Physio object
        Physiological data
    """
    # Create the output directory if not existing
    os.makedirs(os.path.join(outdir, "figures"), exist_ok=True)

    for figure in figures:
        # Get the plot name from the name of the function that was ran
        plot_name = "_".join(figure.__name__.split("_")[1:])

        # Run the function to generate the figure
        if figure.__name__ == "plot_histogram":
            # plot histogram takes as input the peak distance or peak height,
            # while the other function take a peakdet Physio object

            data = peak_detection(data)
            # Plot histogram of peak distance
            peak_dist = peak_distance(data)
            fig, _ = figure(peak_dist)

            plot_name = "histogram_peak_distance"
            # TO IMPLEMENT the subject name should be automatically read when the data are loaded
            fig.savefig(os.path.join(outdir, "figures", f"sub-01_desc-{plot_name}.svg"))

            # Plot histogram of peak amplitude
            peak_ampl = peak_amplitude(data)
            fig, _ = figure(peak_ampl)

            plot_name = "histogram_peak_distance"
            fig.savefig(os.path.join(outdir, "figures", f"sub-01_desc-{plot_name}.svg"))

        else:
            fig, _ = figure(data)
            # Save the figure
            fig.savefig(os.path.join(outdir, "figures", f"sub-01_desc-{plot_name}.svg"))


def run_metrics(metrics_dict, data):
    """
    Compute signal metrics, sharing detected peaks across peak-based metrics.

    Parameters
    ----------
    metrics_dict : dict
        Map each signal extractor to the metrics to compute on its output.
    data : np.ndarray or peakdet Physio object
        Peak amplitude and distance require a Physio object with a sampling rate.

    Returns
    -------
    pandas.DataFrame
        A dataframe containing the value of each metric
    """
    metrics_df = pd.DataFrame()
    name_list = []
    value_list = []
    peak_data = None
    for extractor, metrics in metrics_dict.items():
        if extractor in (peak_amplitude, peak_distance):
            if peak_data is None:
                peak_data = data if has_peaks(data) else peak_detection(data)
            result = extractor(peak_data)
        else:
            result = extractor(data)

        for metric in metrics:
            value_list.append(metric(result))
            name_list.append(extractor.__name__ + "_" + metric.__name__)

        metrics_df = pd.DataFrame(
            list(zip(name_list, value_list)), columns=["Metric", "Value"]
        )

    return metrics_df


def save_metrics(metrics_df, outdir, to_csv=False):
    """
    Save the metrics in the defined output path

    Parameters
    ----------
    metrics_df : pd.Dataframe
        A dataframe gathering the value of the metrics
    outdir : string
        Physiological data
    to.csv : boolean
        If true save in CSV format otherwise save to JSON

    Returns
    -------
    Dataframe :obj:`panda.dataframe`
        A dataframe containing the value of each metric
    """
    # TO IMPLEMENT : there may be a bug associated to the next line IsDirectoryError
    os.makedirs(outdir, exist_ok=True)
    if to_csv:
        metrics_df.to_csv(os.path.join(outdir, "metrics.csv"), index=False)
    else:
        metrics_df.to_json(os.path.join(outdir, "metrics.json"))
