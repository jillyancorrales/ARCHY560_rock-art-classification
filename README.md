# README


<link href="Readme_files/libs/htmltools-fill-0.5.9/fill.css" rel="stylesheet" />
<script src="Readme_files/libs/htmlwidgets-1.6.4/htmlwidgets.js"></script>
<script src="Readme_files/libs/jquery-3.6.0/jquery-3.6.0.min.js"></script>
<link href="Readme_files/libs/leaflet-1.3.1/leaflet.css" rel="stylesheet" />
<script src="Readme_files/libs/leaflet-1.3.1/leaflet.js"></script>
<link href="Readme_files/libs/leafletfix-1.0.0/leafletfix.css" rel="stylesheet" />
<script src="Readme_files/libs/proj4-2.6.2/proj4.min.js"></script>
<script src="Readme_files/libs/Proj4Leaflet-1.0.1/proj4leaflet.js"></script>
<link href="Readme_files/libs/rstudio_leaflet-1.3.1/rstudio_leaflet.css" rel="stylesheet" />
<script src="Readme_files/libs/leaflet-binding-2.2.3/leaflet.js"></script>
<link href="Readme_files/libs/leaflet-markercluster-1.0.5/MarkerCluster.css" rel="stylesheet" />
<link href="Readme_files/libs/leaflet-markercluster-1.0.5/MarkerCluster.Default.css" rel="stylesheet" />
<script src="Readme_files/libs/leaflet-markercluster-1.0.5/leaflet.markercluster.js"></script>
<script src="Readme_files/libs/leaflet-markercluster-1.0.5/leaflet.markercluster.freezable.js"></script>
<script src="Readme_files/libs/leaflet-markercluster-1.0.5/leaflet.markercluster.layersupport.js"></script>

## Hypothesis

Hypothesis: There are discernible spatial clusters in the motifs of the
Kokentau ochre rock art paintings.

Null Hypothesis: There is no spatial patterning in the motifs within the
Kokentau ochre rock art paintings.

Alternative Explanation: The data collected within the Kokentau Database
is biased - perhaps some motifs are easier to see or classify than
others, leading to more of these in the data.

## Variables

``` r
# Import data
library(dplyr)
```

    Attaching package: 'dplyr'

    The following objects are masked from 'package:stats':

        filter, lag

    The following objects are masked from 'package:base':

        intersect, setdiff, setequal, union

``` r
attributes <- readxl::read_excel("data/Kokentau_Attributes.xlsx")

# Select columns and show the first five rows
features <- attributes |> select( `Number`, `N`, `E`, `Amount of figures`, `Anthropomorphic stick figures`, `Panel.bodied anthropomorphs`, `Zoomorphs`, `Geometric motifs`, `Undetermined motifs`)

features_sample <- features |> slice_head(n = 5)
```

The main variables of interest here are the spatial information,
recorded in the ‘N’ and ‘E’ (Northing and Easting) columns of the data
set, and the motifs classified in the
columns`Anthropomorphic stick figures`, `Panel-bodied anthropomorphs`,
`Zoomorphs`, `Geometric motifs`, `Undetermined motifs`. These are the
input variables that are needed for the current project. In addition, I
included the total number of figures recorded to compare with the
numbers classified in each column and the `Number` column to act as an
identifier. For this project, the weakest link is the
`Undetermined motifs` column, which the researchers used to record the
motifs that could not be classified. I think that this column is the
weakest link because it lumps together anything that could not be
classified, no matter what they look like. These may end up as outliers
or complicating factors. I don’t think any variables are necessarily
missing.

## A First Look without Machine Learning

Because I am interested in spatial clustering, I am creating a basic map
in order to see if there are any identifiable clusters in the data. To
do so, I will plot each point on the map and color-code them by motif
type. As there are several motifs within one latitude/ longitude, the
map will be interactive using the leaflet package so that users can
click through different motif clusters.

``` r
# Import packages
library(leaflet)
library(tidyr)
library(ca)
```

    Warning: package 'ca' was built under R version 4.6.2

``` r
library(dplyr)
library(tibble)

# Rename northing and easting columns
features <-rename(features, lng = E, lat = N)
features$lng <- as.numeric(features$lng)
features$lat <- as.numeric(features$lat)

#Transform to tidy data
features_tidy <-  pivot_longer(features, 
                               cols= `Anthropomorphic stick figures`:`Undetermined motifs`, 
                               names_to = "motifs", 
                               values_to = "frequency") |>
  filter(frequency > 0)

#Remove unknowns from the tidy data

features_clean <- features_tidy |> filter_out(motifs == "Undetermined motifs")



# Create Map
map <- leaflet(features_clean) %>%
  addTiles() %>%
  setView(lng = 79.6, lat = 49.8, zoom = 10) %>% 
  addCircleMarkers(lng = ~lng, lat = ~lat,
                   radius = 5,
                   fill = TRUE,
                   stroke = FALSE,
                   clusterOptions = markerClusterOptions(),
                   color = ~case_when(motifs == "Anthropomorphic stick figures" ~ "red",
                                      motifs == "Panel.bodied anthropomorphs" ~ "darkgreen",
                                      motifs == "Zoomorphs" ~ "orange",
                                      motifs == "Geometric motifs" ~ "blue"
                                      ), 
                   popup = ~paste0("<b>Motif:</b> ", motifs, "<br>","<b>Frequency:</b> ", frequency)) |>
                     addLegend(position = "bottomright", 
                               colors = c("red", "darkgreen", "orange", "blue"),
                               labels = c("Anthropomorphic stick figures", "Panel-bodied anthropomorphs",
                                          "Zoomorphs","Geometric motifs"))


map
```

<div id="fig-features-visualization">

<div class="leaflet html-widget html-fill-item" id="htmlwidget-028dc702cb8f9ff44999" style="width:672px;height:480px;"></div>
<script type="application/json" data-for="htmlwidget-028dc702cb8f9ff44999">{"x":{"options":{"crs":{"crsClass":"L.CRS.EPSG3857","code":null,"proj4def":null,"projectedBounds":null,"options":{}}},"calls":[{"method":"addTiles","args":["https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",null,null,{"minZoom":0,"maxZoom":18,"tileSize":256,"subdomains":"abc","errorTileUrl":"","tms":false,"noWrap":false,"zoomOffset":0,"zoomReverse":false,"opacity":1,"zIndex":1,"detectRetina":false,"attribution":"&copy; <a href=\"https://openstreetmap.org/copyright/\">OpenStreetMap<\/a>,  <a href=\"https://opendatacommons.org/licenses/odbl/\">ODbL<\/a>"}]},{"method":"addCircleMarkers","args":[[49.84513,49.84513,49.84513,49.854313,49.854313,49.854313,49.854313,49.854328,49.854328,49.854328,49.854329,49.854329,49.8543036622116,49.857625,49.857625,49.857625,49.857832,49.857965,49.857795,49.857795,49.858903,49.858903,49.858903,49.86003,49.859797,49.859762,49.859762,49.859762,49.859791,49.859791,49.859835,49.859783,49.859783,49.859822,49.859822,49.859742,49.85981,49.85981,49.8597937901674,49.859376,49.859376,49.859376,49.859376,49.859446,49.859446,49.859446,49.8594283,49.8594283,49.859415,49.859415,49.8593183,49.8593183,49.8593183,49.8592533,49.8592533,49.8593917,49.859318,49.859318,49.85924,49.859183,49.859183,49.8591699999999,49.862386,49.862386,49.864191,49.864191,49.864191,49.864199,49.864824,49.865159,49.865867,49.865867,49.865868,49.865983,49.865983,49.865983,49.86651,49.86651,49.8666193665602,49.866894,49.866894,49.866894,49.8668547075608,49.867048,49.867145,49.867145,49.8672499571741,49.8672499571741,49.8672499571741,49.8458267,49.857675,49.8576831032935,49.8634867,49.865495,49.865525619299,49.865525619299,49.865525619299,49.866065,49.8670483,49.8670483,49.8670483,49.8679217,49.8678333,49.86812,49.8685617,49.866345,49.866345,49.860725,49.860725,49.860725,49.8592317,49.8593067,49.8592967,49.8592967,49.8605383,49.8631883,49.8631883,49.8631883,49.8643067,49.8643067,49.8441217,49.8441217,49.8441217,49.8441217,49.856926,49.856926],[79.607938,79.607938,79.607938,79.60147499999999,79.60147499999999,79.60147499999999,79.60147499999999,79.601355,79.601355,79.601355,79.601371,79.60129000000001,79.60146388789261,79.60060900000001,79.60060900000001,79.60060900000001,79.60087,79.60051799999999,79.600472,79.600472,79.59959600000001,79.59959600000001,79.59959600000001,79.60185,79.601596,79.601851,79.601851,79.601851,79.601821,79.601821,79.601884,79.601871,79.601871,79.601722,79.601722,79.601676,79.601878,79.601878,79.60187405663009,79.605751,79.605751,79.605751,79.605751,79.605608,79.605608,79.605608,79.60558,79.60558,79.60569169999999,79.60569169999999,79.60559000000001,79.60559000000001,79.60559000000001,79.6055083,79.6055083,79.60554329999999,79.61448300000001,79.61448300000001,79.61475299999999,79.614653,79.614653,79.614576,79.593022,79.593022,79.60281500000001,79.60281500000001,79.60281500000001,79.60264100000001,79.59815399999999,79.597498,79.596538,79.596538,79.596537,79.601061,79.601061,79.601061,79.60230300000001,79.60230300000001,79.6025451886447,79.604522,79.604522,79.604522,79.60474289731511,79.605564,79.605727,79.605727,79.60589675287891,79.60589675287891,79.60589675287891,79.596765,79.59775670000001,79.5977495495972,79.6043217,79.60893830000001,79.6090107586146,79.6090107586146,79.6090107586146,79.6085183,79.6081717,79.6081717,79.6081717,79.6069517,79.60675500000001,79.60567500000001,79.6055633,79.616085,79.616085,79.5930817,79.5930817,79.5930817,79.5912233,79.5907883,79.59029169999999,79.59029169999999,79.5874067,79.58952499999999,79.58952499999999,79.58952499999999,79.5894517,79.5894517,79.60097500000001,79.60097500000001,79.60097500000001,79.60097500000001,79.612562,79.612562],5,null,null,{"interactive":true,"className":"","stroke":false,"color":["red","darkgreen","blue","red","darkgreen","orange","blue","red","darkgreen","blue","darkgreen","darkgreen","red","red","orange","blue","red","red","red","orange","red","darkgreen","blue","darkgreen","darkgreen","red","darkgreen","orange","red","darkgreen","blue","red","darkgreen","darkgreen","blue","blue","darkgreen","darkgreen","red","red","darkgreen","orange","blue","red","darkgreen","blue","red","darkgreen","red","darkgreen","red","darkgreen","blue","red","darkgreen","blue","red","darkgreen","darkgreen","red","blue","darkgreen","red","darkgreen","red","darkgreen","blue","darkgreen","red","red","red","darkgreen","darkgreen","red","darkgreen","blue","red","darkgreen","red","red","darkgreen","orange","red","red","orange","blue","red","orange","blue","blue","darkgreen","red","red","red","red","darkgreen","blue","red","red","darkgreen","blue","red","darkgreen","blue","red","red","darkgreen","red","darkgreen","blue","blue","darkgreen","red","darkgreen","blue","red","darkgreen","blue","red","darkgreen","red","darkgreen","orange","blue","red","darkgreen"],"weight":5,"opacity":0.5,"fill":true,"fillColor":["red","darkgreen","blue","red","darkgreen","orange","blue","red","darkgreen","blue","darkgreen","darkgreen","red","red","orange","blue","red","red","red","orange","red","darkgreen","blue","darkgreen","darkgreen","red","darkgreen","orange","red","darkgreen","blue","red","darkgreen","darkgreen","blue","blue","darkgreen","darkgreen","red","red","darkgreen","orange","blue","red","darkgreen","blue","red","darkgreen","red","darkgreen","red","darkgreen","blue","red","darkgreen","blue","red","darkgreen","darkgreen","red","blue","darkgreen","red","darkgreen","red","darkgreen","blue","darkgreen","red","red","red","darkgreen","darkgreen","red","darkgreen","blue","red","darkgreen","red","red","darkgreen","orange","red","red","orange","blue","red","orange","blue","blue","darkgreen","red","red","red","red","darkgreen","blue","red","red","darkgreen","blue","red","darkgreen","blue","red","red","darkgreen","red","darkgreen","blue","blue","darkgreen","red","darkgreen","blue","red","darkgreen","blue","red","darkgreen","red","darkgreen","orange","blue","red","darkgreen"],"fillOpacity":0.2},{"showCoverageOnHover":true,"zoomToBoundsOnClick":true,"spiderfyOnMaxZoom":true,"removeOutsideVisibleBounds":true,"spiderLegPolylineOptions":{"weight":1.5,"color":"#222","opacity":0.5},"freezeAtZoom":false},null,["<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 53","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 6","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 5","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 6","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 31","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 6","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 5","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 9","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 6","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 9","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 5","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 7","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 5","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 16","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 12","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 37","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 12","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 5","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 8","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 7","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 29","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 12","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 4","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 2","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 3","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 11","<b>Motif:<\/b> Zoomorphs<br><b>Frequency:<\/b> 11","<b>Motif:<\/b> Geometric motifs<br><b>Frequency:<\/b> 40","<b>Motif:<\/b> Anthropomorphic stick figures<br><b>Frequency:<\/b> 1","<b>Motif:<\/b> Panel.bodied anthropomorphs<br><b>Frequency:<\/b> 2"],null,null,{"interactive":false,"permanent":false,"direction":"auto","opacity":1,"offset":[0,0],"textsize":"10px","textOnly":false,"className":"","sticky":true},null]},{"method":"addLegend","args":[{"colors":["red","darkgreen","orange","blue"],"labels":["Anthropomorphic stick figures","Panel-bodied anthropomorphs","Zoomorphs","Geometric motifs"],"na_color":null,"na_label":"NA","opacity":0.5,"position":"bottomright","type":"unknown","title":null,"extra":null,"layerId":null,"className":"info legend","group":null}]}],"setView":[[49.8,79.59999999999999],10,[]],"limits":{"lat":[49.8441217,49.8685617],"lng":[79.5874067,79.616085]}},"evals":[],"jsHooks":[]}</script>

Figure 1: Map showing the location and type of motifs in the dataset

</div>

<a href="#fig-features-visualization" class="quarto-xref">Figure 1</a>
shows each point in the Kokentau database plotted in its spatial
location and color coded by motif type. On first glance, there does not
appear to be any discernible pattern in the motifs. One thing that I did
notice was that the southern cliff faces appear to mostly have geometric
and undetermined motifs while the more northern cliff faces included a
wider array. While this figure alone does not appear to show strong
evidence of spatial clustering, a machine learning method could
quantitatively examine whether any clustering exists that may not be
evident in a map alone.

## Predictions

As I will be using primarily unsupervised learning methods, such as
spatially constrained clustering and random forest with
cross-validation, I expect that my output will be maps and confusion
matrices. Since the project is focusing on a spatial clustering
question, my benchmark will be a random model - the clustering method
and random forest should have stronger results than a random model.

If my hypothesis is right, the output will include a map with distinct
spatial clusters and the benchmark will show a higher accuracy (lower
error rates) than the null model in the random forest and k-fold
cross-validation.

If my null hypothesis is right, the output will be a map without
distinct spatial clusters and the benchmark will show an equivalent or
lower accuracy than the null model.

If my alternative explanation is right, the output may be similar to
that for a correct hypothesis, with distinct spatial clusters. The
benchmark will show stronger accuracy than a random model, but perhaps
it will not be as strong as if the hypothesis is correct. If clusters
exist because of collection biases, then they might not appear as
strongly as intentional clustering.

## Methods

In order to address the research question, we will use correspondence
analysis (using the R package `ca`) paired with probabilistic
co-occurrence modeling (using the R package `cooccur`). This test will
allow us to address whether there is intra-panel patterning in the
selection of motifs. The results of the correspondence analysis will be
validated by the creation of null model in the probabilistic
co-occurrence modeling step. The null model generated illustrates the
probability that two motifs occur together randomly. In this step, the
key columns within the dataset will be the `Number`,
`Anthropomorphic stick figures`, `Panel.bodied anthropomorphs`,
`Zoomorphs`, and `Geometric motifs` from the dataset available from
Zaitceva, Olga, Vodyasov, Evgeny, and Vavulin, Mikhail. The Kokentau
Ochre Rock Paintings Dataset. Version 2. Zenodo. 2026.
https://doi.org/10.5281/zenodo.18665683. In terms of data
pre-processing, we remove the undetermined motifs by not including the
column where the data is stored in the analysis. Correspondence analysis
is relatively common for archaeological questions, as Alberti (2013, 25)
notes. However, for spatial analysis, some have discarded correspondence
analysis when clustering is already known, such as within the work of
Intxaurbe et al. (2024), who also use multivariate statistics in concert
with spatial analysis.

To address whether or not there is spatial patterning, we will generate
General Additive Models (GAM) for each of the motifs classes, excluding
undetermined motifs (using the R package `mgcv`). We will also generate
a null model as a validation measure. Thus, in order for the results to
be significant, the GAM models will be compared with the null and must
do better than the null model. The key columns are the spatial
information (stored in `lat` and `lng`) along with the `Number` and
`Anthropomorphic stick figures`, `Panel.bodied anthropomorphs`,
`Zoomorphs`, and `Geometric motifs` columns.

## Results

``` r
# correspondence analysis - make sure number column is character, not numeric data
features$Number <- as.character(features$Number)


features_c <- features |> 
  select(Number, `Anthropomorphic stick figures`, `Panel.bodied anthropomorphs`, Zoomorphs, `Geometric motifs`) |>
  column_to_rownames(var = "Number")

colSums(is.na(features_c))
```

    Anthropomorphic stick figures   Panel.bodied anthropomorphs 
                                0                             0 
                        Zoomorphs              Geometric motifs 
                                0                             0 

``` r
sum(is.na(features_c))
```

    [1] 0

``` r
features_c <- features_c[rowSums(features_c) > 0, ]

ca_result <- ca(features_c)

# plot 
plot(ca_result)
```

<div id="fig-correspondence">

![](Readme_files/figure-commonmark/fig-correspondence-1.png)

Figure 2: Plot showing the results of the correspondence analysis, in
which panel numbers are plotted in blue and motif types are plotted in
red

</div>

<a href="#fig-correspondence" class="quarto-xref">Figure 2</a> shows the
results of the correspondence analysis. As we can see, approximately 81
percent of the variance in the data is explained by these two
dimensions. In addition, the figure shows that Geometric and Zoomorphic
motifs appear to cluster together, with Panel-Bodied Anthropomorphs
separating from this cluster. This may indicate that there is some
patterning in the selection of motifs within panels.

Next, we create a null model to see if the results are better than
random. To do so, we create a co-occurrence null model using the R
package `cooccur`.

``` r
# from counts > presence/ absence

presence <- 
  table(features_clean$Number, features_clean$motifs)

presence[presence > 0] <- 1

# set as matrix
class(presence) <- "matrix"
 str(presence)
```

     num [1:70, 1:4] 1 1 1 1 0 1 1 1 1 1 ...
     - attr(*, "dimnames")=List of 2
      ..$ : chr [1:70] "1-1" "10-1" "11-1" "12-1" ...
      ..$ : chr [1:4] "Anthropomorphic stick figures" "Geometric motifs" "Panel.bodied anthropomorphs" "Zoomorphs"

<div id="tbl-cooccur">

Table 1: Results of the co-occurrence null model, in which the p_lt and
p_gt express the probability that the motif pairs occur greater or less
than the null model

``` r
# create a co-occurrence null model using cooccur 

library(cooccur)

mat <- matrix(as.numeric(presence), 
              nrow = nrow(presence), 
              dimnames = dimnames(presence))
mat <- t(mat) 

co_features <- cooccur(mat,
                    type = "spp_site",
                    thresh = TRUE,
                    spp_names = TRUE) 
```

<div class="cell-output cell-output-stdout">

      |                                                                            
      |                                                                      |   0%
      |                                                                            
      |=======                                                               |  10%
      |                                                                            
      |==============                                                        |  20%
      |                                                                            
      |=====================                                                 |  30%
      |                                                                            
      |============================                                          |  40%
      |                                                                            
      |                                                                      |   0%
      |                                                                            
      |===================================                                   |  50%
      |                                                                            
      |==========================================                            |  60%
      |                                                                            
      |=================================================                     |  70%
      |                                                                            
      |========================================================              |  80%
      |                                                                            
      |===============================================================       |  90%
      |                                                                            
      |======================================================================| 100%

</div>

``` r
 co_features$results
```

<div class="cell-output cell-output-stdout">

      sp1 sp2 sp1_inc sp2_inc obs_cooccur prob_cooccur exp_cooccur    p_lt    p_gt
    1   1   2      48      26          17        0.255        17.8 0.42736 0.76159
    2   1   3      48      43          29        0.421        29.5 0.50608 0.69662
    3   1   4      48       9           8        0.088         6.2 0.97421 0.15344
    4   2   3      26      43          15        0.228        16.0 0.40364 0.77318
    5   2   4      26       9           6        0.048         3.3 0.98933 0.05756
    6   3   4      43       9           5        0.079         5.5 0.48301 0.77676
                           sp1_name                    sp2_name
    1 Anthropomorphic stick figures            Geometric motifs
    2 Anthropomorphic stick figures Panel.bodied anthropomorphs
    3 Anthropomorphic stick figures                   Zoomorphs
    4              Geometric motifs Panel.bodied anthropomorphs
    5              Geometric motifs                   Zoomorphs
    6   Panel.bodied anthropomorphs                   Zoomorphs

</div>

</div>

The probability co-occurrence model plots how the different motif types
relate to each other. It calculates both the probability of two
different motif types occurring randomly (prob-cooccur) and the
probability observed in the dataset. From
<a href="#tbl-cooccur" class="quarto-xref">Table 1</a>, only one motif
pair shows near statistically significant results, the Geometric and
Zoomorphic motif types, meaning that their co-occurrence may not be
random. All the other pairs seem to fall within the expected
co-occurrence if they were placed randomly. Further, it is a positive
correlation, meaning that they are more likely to occur together
(attraction) instead of separately. This mirrors the results found in
<a href="#fig-correspondence" class="quarto-xref">Figure 2</a>, which
showed that Geometric and Zoomorphic motifs seemed to cluster. However,
it does not explain the distance that Panel-Bodied Anthropomorphs have
on the exploratory graph.

In sum, the results of
<a href="#tbl-cooccur" class="quarto-xref">Table 1</a> the shows that
there does seem to be some patterning within motif distribution, with
geomorphic and zoomorphic motifs more likely to occur together than a
random selection. We now move to a spatial analysis in order to explore
whether there is regional patterning in the distribution of rock art. To
do so, we will apply a GAM (Generalized Additive Model) to the spatial
data.

## Spatial Patterning Analysis with Generalized Additive Models

``` r
# Written by AI

library(mgcv)
```

    Loading required package: nlme

    Attaching package: 'nlme'

    The following object is masked from 'package:dplyr':

        collapse

    This is mgcv 1.9-4. For overview type '?mgcv'.

``` r
# Prepare data: ensure numeric coordinates and select relevant columns
# Rename columns to valid R names for formula compatibility
gam_data <- attributes |>
  dplyr::select(Number, N, E, 
         stick = `Anthropomorphic stick figures`, 
         panel = `Panel.bodied anthropomorphs`, 
         zoo = Zoomorphs, 
         geo = `Geometric motifs`) |>
  mutate(
    N = as.numeric(N),
    E = as.numeric(E)
  )

# Map short names to full names for output
motif_names <- c(
  stick = "Anthropomorphic stick figures",
  panel = "Panel-bodied anthropomorphs",
  zoo = "Zoomorphs",
  geo = "Geometric motifs"
)
motif_cols <- names(motif_names)

# Check for missing values
cat("Missing values per column:\n")
```

    Missing values per column:

``` r
print(colSums(is.na(gam_data)))
```

    Number      N      E  stick  panel    zoo    geo 
         0      0      0      0      0      0      0 

``` r
# Fit GAM for each motif type
gam_results <- list()
```

``` r
for (motif in motif_cols) {
  form <- as.formula(paste0(motif, " ~ te(E, N, k = 5)"))
  gam_fit <- gam(form, data = gam_data, family = nb(), method = "ML")
  gam_results[[motif]] <- gam_fit
  
  cat("\n===", motif_names[motif], "===\n")
  print(summary(gam_fit))
  gam.check(gam_fit)
  
  # Recheck dispersion - should now be close to 1
  disp <- sum(residuals(gam_fit, type = "pearson")^2) / df.residual(gam_fit)
  cat("Dispersion (should be ~1 now):", round(disp, 2), "\n")
}
```

    === Anthropomorphic stick figures ===

    Family: Negative Binomial(0.506) 
    Link function: log 

    Formula:
    stick ~ te(E, N, k = 5)

    Parametric coefficients:
                Estimate Std. Error z value Pr(>|z|)    
    (Intercept)   1.0195     0.1794   5.684 1.31e-08 ***
    ---
    Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

    Approximate significance of smooth terms:
              edf Ref.df Chi.sq p-value
    te(E,N) 6.653  8.447  13.02   0.126

    R-sq.(adj) =  0.0292   Deviance explained = 20.7%
    -ML = 167.31  Scale est. = 1         n = 75

![](Readme_files/figure-commonmark/unnamed-chunk-2-1.png)

    Method: ML   Optimizer: outer newton
    full convergence after 5 iterations.
    Gradient range [-3.445691e-06,-5.740531e-07]
    (score 167.314 & scale 1).
    Hessian positive definite, eigenvalue range [0.1584971,19.62194].
    Model rank =  25 / 25 

    Basis dimension (k) checking results. Low p-value (k-index<1) may
    indicate that k is too low, especially if edf is close to k'.

               k'   edf k-index p-value
    te(E,N) 24.00  6.65    0.79    0.35
    Dispersion (should be ~1 now): 1.29 

    === Panel-bodied anthropomorphs ===

    Family: Negative Binomial(0.948) 
    Link function: log 

    Formula:
    panel ~ te(E, N, k = 5)

    Parametric coefficients:
                Estimate Std. Error z value Pr(>|z|)  
    (Intercept)   0.3905     0.1543   2.531   0.0114 *
    ---
    Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

    Approximate significance of smooth terms:
              edf Ref.df Chi.sq p-value  
    te(E,N) 3.065  3.128  7.983  0.0509 .
    ---
    Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

    R-sq.(adj) =  -0.0999   Deviance explained = 8.37%
    -ML = 126.36  Scale est. = 1         n = 75

![](Readme_files/figure-commonmark/unnamed-chunk-2-2.png)

    Method: ML   Optimizer: outer newton
    full convergence after 10 iterations.
    Gradient range [-8.312845e-05,-2.378334e-06]
    (score 126.3574 & scale 1).
    Hessian positive definite, eigenvalue range [0.000541209,9.8731].
    Model rank =  25 / 25 

    Basis dimension (k) checking results. Low p-value (k-index<1) may
    indicate that k is too low, especially if edf is close to k'.

               k'   edf k-index p-value
    te(E,N) 24.00  3.06    0.99    0.85
    Dispersion (should be ~1 now): 1.16 

    === Zoomorphs ===

    Family: Negative Binomial(0.122) 
    Link function: log 

    Formula:
    zoo ~ te(E, N, k = 5)

    Parametric coefficients:
                Estimate Std. Error z value Pr(>|z|)    
    (Intercept)  -1.7740     0.4971  -3.569 0.000359 ***
    ---
    Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

    Approximate significance of smooth terms:
              edf Ref.df Chi.sq p-value
    te(E,N) 3.829  4.367  6.406   0.197

    R-sq.(adj) =  0.306   Deviance explained = 33.8%
    -ML = 42.398  Scale est. = 1         n = 75

![](Readme_files/figure-commonmark/unnamed-chunk-2-3.png)

    Method: ML   Optimizer: outer newton
    full convergence after 12 iterations.
    Gradient range [-9.389888e-06,5.818746e-06]
    (score 42.39754 & scale 1).
    Hessian positive definite, eigenvalue range [9.384703e-06,3.373254].
    Model rank =  25 / 25 

    Basis dimension (k) checking results. Low p-value (k-index<1) may
    indicate that k is too low, especially if edf is close to k'.

               k'   edf k-index p-value  
    te(E,N) 24.00  3.83    0.58   0.075 .
    ---
    Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1
    Dispersion (should be ~1 now): 0.65 

    === Geometric motifs ===

    Family: Negative Binomial(0.216) 
    Link function: log 

    Formula:
    geo ~ te(E, N, k = 5)

    Parametric coefficients:
                Estimate Std. Error z value Pr(>|z|)
    (Intercept)   0.1208     0.2747    0.44     0.66

    Approximate significance of smooth terms:
              edf Ref.df Chi.sq p-value
    te(E,N) 4.237  4.828  7.659   0.209

    R-sq.(adj) =  0.132   Deviance explained = 18.7%
    -ML = 100.69  Scale est. = 1         n = 75

![](Readme_files/figure-commonmark/unnamed-chunk-2-4.png)

    Method: ML   Optimizer: outer newton
    full convergence after 9 iterations.
    Gradient range [-1.769445e-05,4.958747e-06]
    (score 100.6865 & scale 1).
    Hessian positive definite, eigenvalue range [1.766606e-05,12.47777].
    Model rank =  25 / 25 

    Basis dimension (k) checking results. Low p-value (k-index<1) may
    indicate that k is too low, especially if edf is close to k'.

               k'   edf k-index p-value
    te(E,N) 24.00  4.24    0.83    0.95
    Dispersion (should be ~1 now): 1.61 

<div id="tbl-comparison">

Table 2: Showing the results of the null model compared with the
spatial/motif models generated

``` r
# Model comparison: test if spatial model improves over intercept-only (null) model

# Written by AI

cat("\n=== Model Comparison: Spatial GAM vs Null (Intercept-only) ===\n")
```

<div class="cell-output cell-output-stdout">

    === Model Comparison: Spatial GAM vs Null (Intercept-only) ===

</div>

``` r
model_comparison <- data.frame(
  Motif = character(),
  Null_Deviance = numeric(),
  GAM_Deviance = numeric(),
  Deviance_Explained = numeric(),
  AIC_Null = numeric(),
  AIC_GAM = numeric(),
  Delta_AIC = numeric(),
  stringsAsFactors = FALSE
)

for (motif in motif_cols) {
  # Null model (intercept only) - NB family, ML to match GAM fitting method
  null_form <- as.formula(paste0(motif, " ~ 1"))
  null_fit <- gam(null_form, data = gam_data, family = nb(), method = "ML")
  
  # Spatial GAM - pull from the NB-refit models already in gam_results
  gam_fit <- gam_results[[motif]]
  
  null_dev <- deviance(null_fit)
  gam_dev <- deviance(gam_fit)
  dev_expl <- (null_dev - gam_dev) / null_dev * 100
  
  model_comparison <- rbind(model_comparison, data.frame(
    Motif = motif_names[motif],
    Null_Deviance = round(null_dev, 2),
    GAM_Deviance = round(gam_dev, 2),
    Deviance_Explained = round(dev_expl, 1),
    AIC_Null = round(AIC(null_fit), 2),
    AIC_GAM = round(AIC(gam_fit), 2),
    Delta_AIC = round(AIC(gam_fit) - AIC(null_fit), 2)
  ))
}

print(model_comparison)
```

<div class="cell-output cell-output-stdout">

                                  Motif Null_Deviance GAM_Deviance
    stick Anthropomorphic stick figures         76.93        72.02
    panel   Panel-bodied anthropomorphs         77.40        77.48
    zoo                       Zoomorphs         22.70        22.78
    geo                Geometric motifs         52.02        51.54
          Deviance_Explained AIC_Null AIC_GAM Delta_AIC
    stick                6.4   344.51  344.03     -0.48
    panel               -0.1   263.24  262.78     -0.45
    zoo                 -0.3    94.92   94.29     -0.63
    geo                  0.9   211.96  211.04     -0.92

</div>

</div>

I was suspicious of the results of this analysis, so I used Claude on
Purple to check the code and walk me through the results of the GAM (see
transcript in the “AI Prompt” folder). Using Claude to double check the
concepts and code, I found that the original code written by Nemotron 3
Ultra used a poisson model and a k-value that forced positive results.
By re-writing the code to use a non-binary function instead of a poisson
and using a lower k-value, I was able to get the results shown in
<a href="#tbl-comparison" class="quarto-xref">Table 2</a>. The table
shows the results of the GAMs for the spatial/motif analysis compared
with a null model. As we can see, there is very little difference
between the null-deviance and the GAM deviance for each of the tables.
This indicates that there is little spatial patterning in the location
of the motifs on a larger scale. This result does not support my initial
hypothesis; instead, it points to the opposite, that at the regional
scale, location alone does not account for motif selection. Instead,
some factors must be considered. Before the final project is due, I
would like to learn more about reading the GAM model so that I can do a
more nuanced reading of these results. I would also like to refine the
tables and figure, and possibly add a figure for the second half of the
analysis.

## Sources (so far)

This correspondence analysis was created and analyzed with the help of
https://petrpajdla.github.io/stat4arch/lect/w04/ca.html,
https://cainarchaeology.weebly.com/interpreting-the-ca-scatterplot-dimensions-interpretation.html,
https://uw.pressbooks.pub/appliedmultivariatestatistics/chapter/ca-dca-and-cca/#Correspondence%20Analysis%20(CA)

prob co-occurrence tutorial:
https://griffithdan.github.io/pages/code_and_data/cooccur.html
