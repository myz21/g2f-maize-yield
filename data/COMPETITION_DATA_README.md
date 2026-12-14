> Converted from `COMPETITION_DATA_README.docx` (provided by the competition organisers) with pandoc. The .docx file is the original.

**Prediction Competition File Information**

Please see: [https://www.maizegxeprediction.org/](https://www.maizegxeprediction.org/) for competition rules and details.

Files provided to the competition participants are as follows and can be downloaded from:

[https://drive.google.com/drive/folders/1IQ3zoxBuuSP9KBYbH5dxicEjovyDtpsu](https://drive.google.com/drive/folders/1IQ3zoxBuuSP9KBYbH5dxicEjovyDtpsu)

**PLEASE NOTE:** All data is provided as is! While we have curated and lightly filtered the data for quality we have **PURPOSELY** left much of the data in raw formats. There is also extensive missing data. These are the realities of working with large agricultural datasets! Please note that maize is grown as a hybrid crop which is the result of the cross of two inbred parents. Therefore, phenotypic training and testing sets display hybrid information. The provided genotypic data set also contains hybrid information derived from inbred genotype data. **Determining which data to use or drop, how to deal with missing values, etc. are important aspects of the competition!**

Provided Training Files:

|                                                           |                     |                |               |
|-----------------------------------------------------------|---------------------|----------------|---------------|
| Training Set Files                                        | Number of:          |                |               |
|                                                           | Unique Environments | Unique Hybrids | Variant Sites |
| 1_Training_Trait_Data_2014_2025.csv                       | 321                 | 6203           | N/A           |
| 2_Training_Meta_Data_2014_2025.csv                        | 320                 | N/A            | N/A           |
| 3_Training_Soil_Data_2015_2025.csv                        | 224                 | N/A            | N/A           |
| 4_Training_Weather_Data_2014_2025_full_year.csv           | 317                 | N/A            | N/A           |
| 4_Training_Weather_Data_2014_2025_seasons_only.csv        | 317                 | N/A            | N/A           |
| 5_Genotype_Data_All_2014_2027_hybrids_2kSites.vcf         | N/A                 | 6277           | 2425          |
| 5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt | N/A                 | 6277           | 2425          |
| 5_Genotype_Data_All_2014_2027_hybrids_400kSites.vcf.gz    | N/A                 | 6277           | 437214        |
| 6_Training_EC_Data_2014_2025.csv                          | 285                 | N/A            | N/A           |

Provided Testing Set Files:

|                                              |                     |                |               |
|----------------------------------------------|---------------------|----------------|---------------|
| Testing Set Files                            | Number of:          |                |               |
|                                              | Unique Environments | Unique Hybrids | Variant Sites |
| 1_Submission_Template_2026.csv               | 27                  | 489            | N/A           |
| 2_Testing_Meta_Data_2026.csv                 | 27                  | N/A            | N/A           |
| 3_Testing_Soil_Data_2026.csv                 | 14                  | N/A            | N/A           |
| 4_Testing_Weather_Data_2026_full_year.csv    | 27                  | N/A            | N/A           |
| 4_Testing_Weather_Data_2026_seasons_only.csv | 27                  | N/A            | N/A           |
| Same Genotype File as above.                 | N/A                 | 6277           | 2425          |
| 6_Testing_EC_Data_2026.csv                   | 26                  | N/A            | N/A           |

Each file contains an “Env” column and/or a “Hybrid” column that can be used as a key for combining it with the other data files. In general, the values in these columns will match across files. However, in some cases they will not match perfectly because extra data exists for one data type or another. **It is up to each participant to determine how they prefer to treat these cases.**

**Submission Template**

The file **1_Submission_Template_2026.csv** only exists for the **testing** set. This file contains the environments and hybrids for which participants will submit yield predictions. Submissions must be made using the EvalAI website (<https://eval.ai/web/challenges/challenge-page/2742/overview>) between December 15, 2026 and January 15, 2027. Participants should add their predictions to the template under the Yield_Mg_ha header and keep the other columns as they are in the template. **Submissions that do not contain all of the locations, hybrids, and headers as listed in the template, and submissions with any missing values will be REJECTED by the EvalAI evaluation script.** The columns in the submission template are as follows:

**Table 1. Description of the columns in the submission template file**

<table>
<tbody>
<tr>
<td><strong>Name</strong>
</td>
<td><strong>Description</strong></td>
</tr>
<tr>
<td>Env
</td>
<td>Environment (combination of location of evaluation and year) that will match fields in environmental data sets
</td>
</tr>
<tr>
<td>Hybrid
</td>
<td>Hybrid name that will match genotype file
</td>
</tr>
<tr>
<td>Yield_Mg_ha
</td>
<td>Grain yield in Mg per ha at 15.5% grain moisture. <strong>(Values to be predicted by participants)</strong>
</td>
</tr>
</tbody>
</table>

**Trait Data**

The file **1_Training_Trait_Data_2014_2025.csv** contains the plot and yield data for the training set. Please note that local checks (including commercial hybrids) have their trait values set to NA. Hybrids called "Local check" are often different hybrids in different environments and commercial hybrids are typically restricted to one or a few environments. Trait means were calculated for each environment and all flowering data from environments with mean Pollen_DAP_days and Silk_DAP_days \< 45 were set to missing. All Plant_Height_cm values from environments with mean Plant_Height_cm \< 125 were set to missing. All Ear_Height_cm values from environments with mean Ear_Height_cm \< 40 were set to missing. All Ear_Height_cm and Plant_Height_cm values from environments with mean ratio of ear to plant height \> 0.75 were set to missing. All Twt_kg_m3 values from environments with mean Twt_kg_m3 \< 600 or \> 1000 were set to missing. Then individual records remaining were set to missing based on the following quality control criteria. Pollen_DAP_days and Silk_DAP_days \< 45 were set to missing. Plant_Height_cm records where Plant_Height_cm \< 120 or \> 350 or ear height to plant height ratio \< 0.25 or \> 0.75 were set to missing. Ear_Height_cm records where Ear_Height_cm \< 25 or \> 200 or ear height to plant height ratio \< 0.25 or \> 0.75 were set to missing. Grain_Moisture values \< 7 were set to missing. Twt_kg_m3 values \< 600 or \> 900 were set to missing.

The Column descriptions are as follows:

**Table 2. Description of the columns in the trait data.**

<table>
<tbody>
<tr>
<td><strong>Name</strong>
</td>
<td><strong>Description</strong></td>
</tr>
<tr>
<td><strong>Env</strong>
</td>
<td>Environment (combination of location of evaluation and year) that will match fields in environmental data sets
</td>
</tr>
<tr>
<td>Year
</td>
<td>Year of evaluation.
</td>
</tr>
<tr>
<td>Field_Location
</td>
<td>G2F field-location name.
</td>
</tr>
<tr>
<td>Experiment
</td>
<td>Experiment name.
</td>
</tr>
<tr>
<td>Replicate
</td>
<td>Large-scale field block.
</td>
</tr>
<tr>
<td>Block
</td>
<td>Smaller-scale field block nested within Replicate.
</td>
</tr>
<tr>
<td>Plot
</td>
<td>Designation of individual experimental unit.
</td>
</tr>
<tr>
<td>Range
</td>
<td>Designation of field range of the plot (ranges are organized perpendicular to corn rows).
</td>
</tr>
<tr>
<td>Pass
</td>
<td>Designation of field pass of the plot (passes are organized parallel to corn rows. Combination of range and pass form coordinate grid system describing location of each plot within the field).
</td>
</tr>
<tr>
<td><strong>Hybrid</strong>
</td>
<td>Hybrid name that will match genotype file if it has been genotyped.
</td>
</tr>
<tr>
<td>Hybrid_orig_name
</td>
<td>Hybrid name as in the DOI.
</td>
</tr>
<tr>
<td>Hybrid_Parent1
</td>
<td>Hybrid’s parental inbred line 1.
</td>
</tr>
<tr>
<td>Hybrid_Parent2
</td>
<td>Hybrid’s parental inbred line 2.
</td>
</tr>
<tr>
<td>Plot_Area_ha
</td>
<td>Calculated plot area in hectares.
</td>
</tr>
<tr>
<td>Date_Planted
</td>
<td>Date the plot was planted. (Month/Day/Year)
</td>
</tr>
<tr>
<td>Date_Harvested
</td>
<td>Date the plot was harvested. (Month/Day/Year)
</td>
</tr>
<tr>
<td>Stand_Count_plants
</td>
<td>Number of plants, per plot, at harvest.
</td>
</tr>
<tr>
<td>Pollen_DAP_days
</td>
<td>Number of days after planting that 50% of plants in the plot began shedding pollen.
</td>
</tr>
<tr>
<td>Silk_DAP_days
</td>
<td>Number of days after planting that 50% of plants in the plot had visible silks.
</td>
</tr>
<tr>
<td>Plant_Height_cm
</td>
<td>Measured as the distance between the base of a plant and the ligule of the flag leaf (centimeter).
</td>
</tr>
<tr>
<td>Ear_Height_cm
</td>
<td>Measured as the distance from the ground to the primary ear bearing node (centimeter).
</td>
</tr>
<tr>
<td>Root_Lodging_plants
</td>
<td>Number of plants per plot that show root lodging.
</td>
</tr>
<tr>
<td>Stalk_Lodging_plants
</td>
<td>Number of plants per plot broken between ground level and top ear node at harvest.
</td>
</tr>
<tr>
<td><strong>Yield_Mg_ha</strong>
</td>
<td>Grain yield in Mg per ha at 15.5% grain moisture, using plot area without alley (Mg/ha).
</td>
</tr>
<tr>
<td>Grain_Moisture
</td>
<td>Water content in grain at harvest (percentage).
</td>
</tr>
<tr>
<td>Twt_kg_m3
</td>
<td>Shelled grain test weight (kg/m<sup>3</sup>), a measure of grain density.
</td>
</tr>
</tbody>
</table>

**Metadata**

The files **2_Training_Meta_Data_2014_2025.csv** and **2_Testing_Meta_Data_2026.csv** contain the basic metadata for the locations and years in the training and test sets. The Column descriptions are as follows:

**Table 3. Description of the columns in the metadata.**

|                                                                    |                                                                                                                                                       |
|--------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Name**                                                           | **Description**                                                                                                                                       |
| Year                                                               | Year of evaluation.                                                                                                                                   |
| Env                                                                | Environment (combination of location of evaluation and year), this will match the Env field in trait training data file, or submission template file. |
| Experiment_Code                                                    | Location code associated with the experiment.                                                                                                         |
| Treatment                                                          | Agronomic management.                                                                                                                                 |
| City                                                               | Town nearest to location of trial.                                                                                                                    |
| Farm                                                               | Name of research farm on which trial was planted.                                                                                                     |
| Field                                                              | Location within farm that trial was planted.                                                                                                          |
| Trial_ID (Assigned by collaborator for internal reference)         | Name created by cooperator for internal use.                                                                                                          |
| Soil_Taxonomic_ID and horizon description, if known                | Description of soil type and/or soil horizons.                                                                                                        |
| Weather_Station_Serial_Number (Last four digits, e.g. m2700s#####) | Unique number found on the weather station.                                                                                                           |
| Weather_Station_Latitude (in decimal numbers NOT DMS)              | The vertical global position of the weather station.                                                                                                  |
| Weather_Station_Longitude (in decimal numbers NOT DMS)             | The horizontal global position of the weather station.                                                                                                |
| Date_weather_station_placed                                        | Date the weather station was placed in the field.                                                                                                     |
| Date_weather_station_removed                                       | Date the weather station was removed from the field.                                                                                                  |
| Previous_Crop                                                      | Cultivated produce grown on the field before this trial.                                                                                              |
| Pre-plant_tillage_method(s)                                        | How soil was prepared before planting.                                                                                                                |
| In-season_tillage_method(s)                                        | How soil was handled after planting.                                                                                                                  |
| Type_of_planter (fluted cone; belt cone; air planter)              | Machine used to plant.                                                                                                                                |
| System_Determining_Moisture                                        | Machine used to measure moisture in grain.                                                                                                            |
| Pounds_Needed_Grain_Moisture                                       | Weight of grain needed for accurate moisture measurements.                                                                                            |
| Latitude_of_Field_Corner\_#1 (lower left)                          | Lower left field corner latitude coordinate.                                                                                                          |
| Longitude_of_Field_Corner\_#1 (lower left)                         | Lower left field corner longitude coordinate.                                                                                                         |
| Latitude_of_Field_Corner\_#2 (lower right)                         | Lower right field corner latitude coordinate.                                                                                                         |
| Longitude_of_Field_Corner\_#2 (lower right)                        | Lower right field corner longitude coordinate.                                                                                                        |
| Latitude_of_Field_Corner\_#3 (upper right)                         | Upper right field corner latitude coordinate.                                                                                                         |
| Longitude_of_Field_Corner\_#3 (upper right)                        | Upper right field corner longitude coordinate.                                                                                                        |
| Latitude_of_Field_Corner\_#4 (upper left)                          | Upper left field corner latitude coordinate.                                                                                                          |
| Longitude_of_Field_Corner\_#4 (upper left)                         | Upper left field corner longitude coordinate.                                                                                                         |
| Cardinal_Heading_Pass_1                                            | Cardinal heading of first pass, i.e., direction of pass 1 looking toward end of field, (in degrees measured clockwise from N=0, S=180)                |
| Irrigated                                                          | Was the experiment irrigated?                                                                                                                         |
| Date_Planted\*                                                     | Date the environment was planted. (Month/Day/Year)                                                                                                    |
| Plot_Area_ha\*                                                     | Calculated plot area in hectares.                                                                                                                     |
| Issue/comment\_#1                                                  | First submission of any issues or comments about the growing season.                                                                                  |
| Issue/comment\_#2                                                  | Second submission of any issues or comments about the growing season.                                                                                 |
| Issue/comment\_#3                                                  | Third submission of any issues or comments about the growing season.                                                                                  |
| Issue/comment\_#4                                                  | Fourth submission of any issues or comments about the growing season.                                                                                 |
| Issue/comment\_#5                                                  | Fifth submission of any issues or comments about the growing season.                                                                                  |
| Issue/comment\_#6                                                  | Sixth submission of any issues or comments about the growing season.                                                                                  |
| Issue/comment\_#7                                                  | Seventh submission of any issues or comments about the growing season.                                                                                |
| Issue/comment\_#8                                                  | Eighth submission of any issues or comments about the growing season.                                                                                 |

\* These columns only appear in 2_Testing_Meta_Data_2026.csv; in the training data, they are columns with per-plot values in 1_Training_Trait_Data_2014_2025.csv

**Soil Data**

The file **3_Training_Soil_Data_2015_2025.csv** and **3_Testing_Soil_Data_2026.csv** contain the basic soil data for the locations and years in the training and test sets. NOTE that no soil data was collected in 2014. The Column descriptions are as follows:

**Table 4. Description of the columns in the soil data.**

<table>
<tbody>
<tr>
<td><strong>Name</strong>
</td>
<td><strong>Description</strong>
</td>
</tr>
<tr>
<td>Year
</td>
<td>Year of evaluation.
</td>
</tr>
<tr>
<td>Env
</td>
<td>Environment (combination of location of evaluation and year).
</td>
</tr>
<tr>
<td>LabID
</td>
<td>Soil laboratory which analyzed the sample.
</td>
</tr>
<tr>
<td>Date Received
</td>
<td>Date Ward Laboratories received the sample.
</td>
</tr>
<tr>
<td>Date Reported
</td>
<td>Date Ward Laboratories processed the sample.
</td>
</tr>
<tr>
<td>E Depth
</td>
<td>Soil sample collection depth.
</td>
</tr>
<tr>
<td>1:1 Soil pH
</td>
<td>Soil pH level in a mixture, by weight, one-part soil to one-part distilled H<sub>2</sub>O.
</td>
</tr>
<tr>
<td>WDRF Buffer pH
</td>
<td>Woodruff method for measuring total soil acidity.
</td>
</tr>
<tr>
<td>1:1 S Salts mmho/cm
</td>
<td>Soluble salts concentration in soil.
</td>
</tr>
<tr>
<td>Texture No
</td>
<td>Particle size analysis (PSA) with mineral components smaller than 2mm.
</td>
</tr>
<tr>
<td>Organic Matter LOI %
</td>
<td>Percentage of organic matter in soil.
</td>
</tr>
<tr>
<td>Nitrate-N ppm N
</td>
<td>Available Nitrates in parts per million (ppm).
</td>
</tr>
<tr>
<td>lbs N/A
</td>
<td>Amount of Nitrogen in pounds per acre.
</td>
</tr>
<tr>
<td>Potassium ppm K
</td>
<td>Available Potassium in ppm.
</td>
</tr>
<tr>
<td>Sulfate-S ppm S
</td>
<td>Available sulfate in ppm.
</td>
</tr>
<tr>
<td>Calcium ppm Ca
</td>
<td>Available Calcium in ppm.
</td>
</tr>
<tr>
<td>Magnesium ppm Mg
</td>
<td>Available Magnesium in ppm.
</td>
</tr>
<tr>
<td>Sodium ppm Na
</td>
<td>Available Sodium in ppm.
</td>
</tr>
<tr>
<td>CEC/Sum of Cations me/100g
</td>
<td>Cation exchange capacity.
</td>
</tr>
<tr>
<td>%H Sat
</td>
<td>Percentage of Hydrogen.
</td>
</tr>
<tr>
<td>%K Sat
</td>
<td>Percentage of Potassium.
</td>
</tr>
<tr>
<td>%Ca Sat
</td>
<td>Percentage of Calcium.
</td>
</tr>
<tr>
<td>%Mg Sat
</td>
<td>Percentage of Magnesium.
</td>
</tr>
<tr>
<td>%Na Sat
</td>
<td>Percentage of Sodium.
</td>
</tr>
<tr>
<td>Mehlich P-III ppm P
</td>
<td>Phosphorus extraction with dilute acid fluoride.
</td>
</tr>
<tr>
<td>% Sand
</td>
<td>Percentage of sand composition in soil sample.
</td>
</tr>
<tr>
<td>% Silt
</td>
<td>Percentage of silt composition in soil sample.
</td>
</tr>
<tr>
<td>% Clay
</td>
<td>Percentage of clay composition in soil sample.
</td>
</tr>
<tr>
<td>Texture
</td>
<td>The proportion of sand, silt, and clay sized particles that make up soil.
</td>
</tr>
<tr>
<td>BpH
</td>
<td>Sikora method for measuring soil acidity.
</td>
</tr>
<tr>
<td>Zinc ppm Zn
</td>
<td>Available Zinc in ppm.
</td>
</tr>
<tr>
<td>Iron ppm Fe
</td>
<td>Available Iron in ppm.
</td>
</tr>
<tr>
<td>Manganese ppm Mn
</td>
<td>Available Manganese in ppm.
</td>
</tr>
<tr>
<td>Copper ppm Cu
</td>
<td>Available Copper in ppm.
</td>
</tr>
<tr>
<td>Boron ppm B
</td>
<td>Available Boron in ppm.
</td>
</tr>
<tr>
<td>Comments
</td>
<td>Comments provided by the collaborator.
</td>
</tr>
</tbody>
</table>

**Weather Data**

The files **4_Training_Weather_Data_2014_2025_full_year.csv and 4_Training_Weather_Data_2014_2025_seasons_only.csv** contain weather data downloaded from the NASA Power website ([https://power.larc.nasa.gov/](https://power.larc.nasa.gov/)) for the locations and years in the training and test sets. For locations where the exact GPS field coordinates are unknown an estimate was made. The “seasons_only” version of each file is identical to the “full_year” version except that it only includes the dates from 14 days prior to planting to 14 days after harvest in each environment. The testing file only has data through Nov 9, 2026, Further descriptions of the weather parameters can be found on the NASA Power website.

**Table 5. Weather Column Descriptions Information.**

<table>
<tbody>
<tr>
<td><strong>Parameter</strong>
</td>
<td><strong>Units</strong>
</td>
<td><strong>Long Name/Description</strong>
</td>
</tr>
<tr>
<td>Env
</td>
<td>N/A
</td>
<td>Environment (combination of location of evaluation and year)
</td>
</tr>
<tr>
<td>Date
</td>
<td>N/A
</td>
<td>Date in YYYYMMDD format
</td>
</tr>
<tr>
<td>T2M
</td>
<td>C
</td>
<td>Temperature at 2 Meters
</td>
</tr>
<tr>
<td>T2M_MIN
</td>
<td>C
</td>
<td>Temperature at 2 Meters Minimum
</td>
</tr>
<tr>
<td>T2M_MAX
</td>
<td>C
</td>
<td>Temperature at 2 Meters Maximum
</td>
</tr>
<tr>
<td>ALLSKY_SFC_SW_DWN*
</td>
<td>MJ/m^2/day
</td>
<td>All Sky Surface Shortwave Downward Irradiance
</td>
</tr>
<tr>
<td>PS
</td>
<td>kPa
</td>
<td>Surface Pressure
</td>
</tr>
<tr>
<td>RH2M
</td>
<td>%
</td>
<td>Relative Humidity at 2 Meters
</td>
</tr>
<tr>
<td>T2MDEW
</td>
<td>C
</td>
<td>Dew/Frost Point at 2 Meters
</td>
</tr>
<tr>
<td>T2MWET
</td>
<td>C
</td>
<td>Wet Bulb Temperature at 2 Meters
</td>
</tr>
<tr>
<td>WS2M
</td>
<td>m/s
</td>
<td>Wind Speed at 2 Meters
</td>
</tr>
<tr>
<td>ALLSKY_SFC_PAR_TOT**
</td>
<td>W/m^2
</td>
<td>All Sky Surface PAR Total
</td>
</tr>
<tr>
<td>QV2M
</td>
<td>g/kg
</td>
<td>Specific Humidity at 2 Meters
</td>
</tr>
<tr>
<td>GWETTOP
</td>
<td>1
</td>
<td>Surface Soil Wetness
</td>
</tr>
<tr>
<td>GWETROOT
</td>
<td>1
</td>
<td>Root Zone Soil Wetness
</td>
</tr>
<tr>
<td>GWETPROF
</td>
<td>1
</td>
<td>Profile Soil Moisture
</td>
</tr>
<tr>
<td>ALLSKY_SFC_SW_DNI**
</td>
<td>MJ/m^2/day
</td>
<td>All Sky Surface Shortwave Downward Direct Normal Irradiance
</td>
</tr>
<tr>
<td>PRECTOTCORR
</td>
<td>mm/day
</td>
<td>Precipitation Corrected
</td>
</tr>
</tbody>
</table>

**\*** Due to lag in NASA Power’s data release, this variable is only available up through Sept 6 2026

**\*\*** Due to lag in NASA Power’s data release, this variable is only available up through Aug 30 2026

**Genotype Data**

The files **5_Genotype_Data_All_2014_2027_hybrids_2kSites.vcf, 5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt (genotype in numeric format), and 5_Genotype_Data_All_2014_2027_hybrids_400kSites.vcf.gz** found in the training set directory contains all of the genotype data for both the training and testing sets. **Please note that there are errors in this dataset, and it is minimally filtered. Please perform your own quality control before using it. Some hybrids included in the training trait data set are not included in the genotype data set because they are either commercial hybrids or their genotype data did not pass quality control filters.** 

These three genotype files, comprising two different versions of the genotype data:

- **5_Genotype_Data_All_2014_2027_hybrids_2kSites.vcf:** 2,425 variant sites in Variant Call Format (.vcf)

- **5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt:** 2,425 variant sites as a numeric matrix

- **5_Genotype_Data_All_2014_2027_hybrids_400kSites.vcf.gz:** A denser set of 437,214 variant sites in Variant Call Format, additionally compressed.

Note that the “2kSites” version of the genotype data contains fewer SNPs than the full number of hybrids so it is not a full rank matrix.   

** **

Variant calls for Genomes to Fields (G2F) materials were obtained using the Practical Haplotype Graph (PHG, Bradbury et al. 2022). The PHG aligns sequencing reads against a database populated with genome assemblies’ sequences, and imputes genotypes based on the haplotypes stored in the database.

 

The Maize 2.1 PHG database’s haplotypes were created from 86 genome assemblies aligned using anchorwave (Song et al. 2022) to the B73 v5 assembly (Hufford et al. 2021). 35 assemblies were downloaded from MaizeGDB (Woodhouse et al.2021), 13 assemblies generated for the G2F project (PRJEB59044), one from (Yang et al.2019), 5 Stiff-stalk assemblies from (Bornowski et al.2021), and 33 were private assemblies shared by collaborators. Nodes for the graph were defined by dividing the B73 genome into genic and intergenic reference ranges based on the Zm-B73-REFERENCE-NAM-5.0_Zm00001eb.1.gff3. Reference range end points were selected in regions where at least 23 of the NAM genomes have 10 or more conserved base pairs. Genic regions with 0.0001 or less divergence and intergenic regions with 0.001 or less divergence were collapsed to a single consensus haplotype.

 

Reads from each inbred were aligned against the PHG pangenome, and the haplotypes matching each read were identified. The imputed path through the graph was then used to call variants at the positions of the AgriPlex Mid-Density Temperate Corn Panel (<https://www.agriplexgenomics.com/temperate-maize-panel>). After removing positions with a minor allele frequency below 1%, the final dataset contained 2,425 variant positions. We also used the positions of the maize 600K SNP genotyping array described by Unterseer et al. (2014). Array positions were lifted over to B73 v5 coordinates with CrossMap. We then removed positions that could not be lifted over, were missing in more than 21 assemblies, or were monomorphic across all 86 assemblies, which left a final dataset of 437,214 variant positions.

Inbreds represented in the 2014-2027 G2F hybrids were sequenced with different technologies during these past years:

- 2014-2017 germplasm was sequenced with GBS (genotyping by sequencing) following the Elshire et al 2011 protocol, and ApeKI as restriction enzyme. Raw data is available under bioproject IDs PRJNA385022, SRP021921, SRP009896, and SRP004282.1

- 2018-2019 germplasm was skim sequenced at ~5x coverage with Nextera libraries in a HiSeq X Ten or NovaSeq 6000. Raw data available under bioproject ID PRJNA530187

- 2020-2021 germplasm was sequenced using Exome capture at WI facilities, with a few samples sequenced as controls using GBS with ApeKI. Raw data available under bioproject ID PRJNA781987

- 2022-2023 germplasm was sequenced using GBS with PstI-MspI as restriction enzymes with the NovaSeq 6000 sequencer. Raw data available under bioproject ID PRJNA956551

- 2024-2025 germplasm was sequenced at ~ 1x coverage using AMRA DNBSEQ technology libraries sequenced with Complete Genomics T7 sequencer. Raw data available under bioproject ID ­PRJNA1142968

- ­2026-2027 germplasm was mostly created from existing inbred lines already genotyped and used during previous years of the project, with the only addition of 34 more Ex-PVP materials.

 

Hybrid genotypes were generated by combining information from their parent inbred lines using the –CreateHybridGenotypesPlugin available in TASSEL 5 (Bradbury et al. 2007). The final file of G2F hybrids contains 6,277 unique hybrids genotyped at 2,425 sites or 437,214 sites.

 

Raw long reads data is available for several of the key founders of populations and testers under bioprojects PRJEB59044 and PRJEB82638. Assemblies from those can be found at MaizeGDB (<https://download.maizegdb.org/G2F_assemblies/>). 

The original germplasm for this project was provided by multiple sources including: the USDA National Plant Germplasm System (NPGS), the USDA Germplasm Enhancement of Maize (GEM) program, and others.

**Environmental Covariate Data**

The files **6_Training_EC_Data_2014_2025.csv** and **6_Testing_EC_Data_2026.csv** contain 203 environmental covariates derived using a published method with only minimal changes related to software version updates (Lopez-Cruz et al. 2023). This simplified/generic model used 200 kg/ha of NO3 fertilization at all locations and the planting densities described in the files above. Phenological periods were estimated based on averages from the training data above and are not specific to any one hybrid.

 

The data headers are the Env header found in related files described above followed by the environmental covariates’ names given by a combination of a variable, and a phenological period. For example, the “SDR_GerEme” column will contain environmental covariates based on the Water Supply-Demand Ratio (SDR) during the phenological period from Germination to emergence (pGerEme). Soil related environmental covariates were summed across soil layers. Unless otherwise noted, environmental covariates were averaged across the noted phenological period. For more in detailed explanations see the tables below and <https://builds.apsim.info/api/nextgen/docs/Maize.pdf>.

 

Variable names:

<table>
<thead>
<tr class="header">
<th><strong>Variable</strong>
</th>
<th><strong>Description</strong>
</th>
</tr>
</thead>
<tbody>
<tr>
<td>TT
</td>
<td>Mean daily Thermal Time (Celsius)
</td>
</tr>
<tr>
<td>CumTT
</td>
<td>Cumulative Thermal Time (Celsius)
</td>
</tr>
<tr>
<td>Eo
</td>
<td>Gets potential evapotranspiration of the whole soil-plant system (mm)
</td>
</tr>
<tr>
<td>Eos
</td>
<td>Gets potential evaporation from soil surface (mm)
</td>
</tr>
<tr>
<td>Es
</td>
<td>Gets the actual (realised) soil water evaporation (mm)
</td>
</tr>
<tr>
<td>ESW
</td>
<td>Gets extractable soil water relative to LL15 (mm)
</td>
</tr>
<tr>
<td>Flow
</td>
<td>Flow. Unsaturated water movement between layers (+ve up)
</td>
</tr>
<tr>
<td>Flux
</td>
<td>Flux. Saturated water flux from each layer to the layer below (mm)
</td>
</tr>
<tr>
<td>Infiltration
</td>
<td>Infiltration (mm)
</td>
</tr>
<tr>
<td>PotInf
</td>
<td>This is set by microclimate and is rainfall less that intercepted by the canopy and residue component
</td>
</tr>
<tr>
<td>PotRunoff
</td>
<td>Gets potential runoff (mm)
</td>
</tr>
<tr>
<td>Runoff
</td>
<td>Runoff (mm)
</td>
</tr>
<tr>
<td>SW
</td>
<td>Amount of water in the soil (mm/mm)
</td>
</tr>
<tr>
<td>T
</td>
<td>Time since start of second state evaporation (days)
</td>
</tr>
<tr>
<td>WaterTable
</td>
<td>Water table
</td>
</tr>
<tr>
<td>CoverGreen
</td>
<td>Total plant green cover from all organs
</td>
</tr>
<tr>
<td>CoverTotal
</td>
<td>Total plant cover from all organs
</td>
</tr>
<tr>
<td>LAI
</td>
<td>Leaf area index
</td>
</tr>
<tr>
<td>biomass
</td>
<td>Above ground Biomass
</td>
</tr>
<tr>
<td>yield
</td>
<td>Grain yield (ton/ha)
</td>
</tr>
<tr>
<td>SDR
</td>
<td>Water Supply-Demand Ratio
</td>
</tr>
<tr>
<td>HI32
</td>
<td>Days with maximum temperature over 32C
</td>
</tr>
<tr>
<td>CumHI32
</td>
<td>Cumulative days with maximum temperature over 32C
</td>
</tr>
</tbody>
</table>

 

Phenological periods:

| **Abbreviation** | **Stage Description**                    |
|------------------|------------------------------------------|
| GerEme           | Germination to emergence                 |
| EmeEnJ           | Emergence to end of juvenile             |
| EnJFlo           | End of juvenile to floral initiation     |
| FloFla           | Floral initiation to flag leaf           |
| FlaFlw           | Flag leaf to flowering                   |
| FlwStG           | Flowering to start of grain fill         |
| StGEnG           | Start of grain fill to end of grain fill |
| EnGMat           | End of grain fill to maturity            |
| MatHar           | Maturity to harvest/ripe                 |

**Dataset Change log**

<table>
<tbody>
<tr>
<td><strong>Date</strong></td>
<td><strong>Description of changes</strong></td>
<td><strong>File(s)</strong></td>
</tr>
<tr>
<td>11/16/2026 9:15AM</td>
<td>Added testing weather data</td>
<td>4_Testing_Weather_Data_2026_full_year.csv
4_Testing_Weather_Data_2026_seasons_only.csv</td>
</tr>
</tbody>
</table>

REFERENCES:

1\. Bradbury et al. The Practical Haplotype Graph, a platform for storing and using pangenomes for imputation. Bioinformatics. 2022 38:3698–702 https://doi.org/10.1093/bioinformatics/btac410

2\. Woodhouse et al. A pan-genomic approach to genome databases using maize as a model system. BMC Plant Biol 2021, 385 https://doi.org/10.1186/s12870-021-03173-5

3\. Yang et al. Genome assembly of a tropical maize inbred line provides insights into structural variation and crop improvement. Nat Genet 2019 51 https://doi.org/10.1038/s41588-019-0427-6

4\. Bornowski et al. Genomic variation within the maize stiff-stalk heterotic germplasm pool. Plant Genome. 2021, 14: e20114 https://doi.org/10.1002/tpg2.20114

5\. Hufford et al. De novo assembly, annotation, and comparative analysis of 26 diverse maize genomes. Science. 2021 373:655-662 https://doi.org/10.1126/science.abg5289

6\. Unterseer et al. A powerful tool for genome analysis in maize: development and evaluation of the high density 600 k SNP genotyping array. BMC Genomics. 2014 15: 823 https://doi.org/10.1186/1471-2164-15-823

7\. Bradbury et al. TASSEL: software for association mapping of complex traits in diverse samples, Bioinformatics.2007 23: 2633-2635 https://doi.org/10.1093/bioinformatics/btm308

8\. Lopez-Cruz, M., Aguate, F.M., Washburn, J.D. et al. Leveraging data from the Genomes-to-Fields Initiative to investigate genotype-by-environment interactions in maize in North America. Nat Commun. 2023, 14:6904 https://doi.org/10.1038/s41467-023-42687-4
