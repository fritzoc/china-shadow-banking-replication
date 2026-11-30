The repository is structured as follows:

Data: Own readme, contains the data provided by the authors.

SRC: Folder with our replication. Structured as follows:

explore_data.py - recreates the descriptive statistics of the authors.

replicate.py - replicates the baseline model of the authors

replicate_figure1.py - replicates figure 1 of the authors, namely the parallel trend test.

replicate_figure2.py - replicates figure 2 of the authors, namely their placebo test.

check_exposure_trend.py - part 1 of our extension. Estimates our trend-controlled regression (Model (2), table 3)

check_preperiod_only.py - part 2 of our extension. Estimates the baseline model for restricted periods (Models (3) and (4), table 3)

