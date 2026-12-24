README_stockholm_daily_sea_level_pressure.txt

This file describes the contents of a dataset with files containing 
processed sub-daily sea level pressure observation data from the Stockholm Old
Astronomical Observatory (59.3417N, 18.0549E) 1756-2012.

The dataset is available at https://bolin.su.se/data/stockholm-historical-slp-daily

The data are availabe in two file formats: 
1. plain text files (.txt) with fixed width on each row between data columns
2. tab-separated-value files (.tsv)

Contact person:

Anders Moberg
Department of Physical Geography
Stockholm University
SE-10691 Stockholm, Sweden
anders.moberg@natgeo.su.se

2019-08-01


Reference:

Moberg A, Bergström H, Ruiz Krigsman J, Svanered O. 2002: Daily air temperature 
and pressure series for Stockholm (1756-1998). Climatic Change 53: 171-212

Project:

IMPROVE - Improved Understanding of Past Climatic Variability from Early Daily 
European Instrumental Sources. EU 4th Framework Programme. Contract
ENV4-CT97-0511. 1998-1999. Co-ordinator: Dario Camuffo, Consiglio Nazionale
delle Ricerche, Istituto di Scienze dell'Atmosfera e del Clima, Padova, Italy.
PI at Stockholm University: Anders Moberg

Original data sources:

1756-1858: Archive of the Royal Swedish Academy of Sciences
1859-now:  Swedish Meteorological and Hydrological Institute (SMHI)

Data for 1756-1838 were digitized at the SMHI. Data for 1839-1960 were digitized
within IMPROVE. Data for 1961-onwards were provided digitally by the SMHI. 


--- File list ---

README_stockholm_daily_sea_level_pressure.txt ( = this file )
txt/stockholm_SLP_1756_2012_hPa_nonhom.txt
txt/stockholm_SLP_1756_2012_hPa_hom.txt
tsv/stockholm_SLP_1756_2012_hPa_nonhom.tsv
tsv/stockholm_SLP_1756_2012_hPa_hom.tsv


Each data file has one day per row and six columns.

Column 1: Year

Column 2: Month

Column 3: Date

Column 4: Morning SLP value

Column 5: Noon SLP value

Column 6: Evening SLP value

Missing observations are flagged with 'NaN'.

The observation hours are given in the dataset at:
https://bolin.su.se/data/stockholm-historical-obs-times


--- Homogenized SLP series ---

stockholm_SLP_1756_2012_hPa_hom.*

	Homogenized Sea Level Pressure 1756-2012, i.e. observed air pressure
	reduced to 0 degC, normal gravity and sea level. Additionally 
	corrected for known and supposed biased barometers and also homogenized 
	against reference stations.
	Unit: hPa

	The corrections and homogeneity adjustments are given in Table VI in 
	Moberg et al. (2002). The last correction of +0.5 hPa given there, that
	starts on 1996.09.09 (noon), is here applied until 2000.02.06 (morning).
	A new barometer was installed this day, according to Hans Alexandersson,
	SMHI (personal communication). No correction is applied here to any data 
	after this installation.

	Typical number of observations per day:
	1756-1784	2
	1785-present	3

--- Non-homogenized SLP series ---

stockholm_SLP_1756_2012_hPa_nonhom.*

	As above, but without the corrections given in Table VI in 
	Moberg et al. (2002).

