* A_local_premium.do -- Design A: the local shrine premium (hexagon level, within district)
*
* Round 1 found that, within a district, an H3 r6 hexagon (~36 km2) holding a shrine is brighter,
* wealthier and more literate than one without, in every shrine source including GeoNames, whose
* coverage leans toward poor places. This file asks whether that is a shrine effect or just that
* shrines sit in old settlements:
*   A1  the premium, source by source (district FE, SEs clustered by district; Conley 50 km for main)
*   A2  placebo: OSM mosques. A mosque marks a settlement as well as a shrine does, and OSM maps both
*       with the same wealth bias. If the shrine coefficient survives next to the mosque one, the
*       premium is not "any place of worship"
*   A3  distance gradient: own hexagon, neighbours (<8 km), 8-16, 16-32 km, vs >32 km
*   A4  growth: nightlight change 2013-2023 (does the premium widen, or is it a level?)
*   A5  heterogeneity: prominent shrines (3+ independent sources); Auqaf vs independent if matched
*   A6  Oster delta: how strong selection on unobservables would have to be to remove the premium
*   A7  trimming: drop the most populous 1% of hexagons (the big-city cores)
*
* Run from pipeline/gis/research/stata:  StataMP-64.exe /e do A_local_premium.do

version 17
clear all
set more off
set maxvar 10000
do _programs.do
capture mkdir results
log using results/A_local_premium.log, replace text

tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/A_local_premium.dta, replace
global RESULTS `h'

import delimited using data/hex.csv, clear asdouble case(preserve) stringcols(1 2 3 4) encoding(utf-8)
keep if pop_kontur_2023 > 0 & !missing(pop_kontur_2023) & district_code != ""
encode district_code, gen(dist)
encode province_code, gen(prov)
gen double lpop = ln(pop_kontur_2023)
gen double lmosq = ln(1 + n_osm_mosque)
gen byte any_mosque = n_osm_mosque > 0
local SRC main_muslim archive_muslim_t doam_muslim_t osm_muslim_t geonames_muslim_t wikidata_muslim_t ///
    final_muslim_t main_hindu main_sikh main
foreach s of local SRC {
    gen byte any_`s' = n_`s' > 0
}
local Y ntl_2023_popw rwi_popw dhsms_women_literate dhsms_men_literate private_facilities_per_100k ///
    gdp_pc_2023_popw ntl_change_13_23 travel_city_min_popw
summarize any_* lpop `Y'

* ---- A1: source by source ---------------------------------------------------------------------
foreach y of local Y {
    foreach s of local SRC {
        quietly reghdfe `y' any_`s' lpop, absorb(dist) vce(cluster dist)
        post_row A A1_premium `y' any_`s' `s' "district FE + log pop" _b[any_`s'] _se[any_`s'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
    }
    * Conley 50 km for the main measure
    conley_fe `y' any_main_muslim lpop, fe(dist) xc(cx_m) yc(cy_m) cutoff(50)
    matrix b = r(b)
    matrix V = r(V)
    post_row A A1_premium `y' any_main_muslim main_muslim "district FE + log pop" `=b[1,1]' ///
        `=sqrt(V[1,1])' . `=r(N)' . conley_50km district "Bartlett kernel"
    conley_fe `y' any_main_muslim lpop, fe(dist) xc(cx_m) yc(cy_m) cutoff(150)
    matrix b = r(b)
    matrix V = r(V)
    post_row A A1_premium `y' any_main_muslim main_muslim "district FE + log pop" `=b[1,1]' ///
        `=sqrt(V[1,1])' . `=r(N)' . conley_150km district "Bartlett kernel"
}

* ---- A2: mosque placebo and horse race ---------------------------------------------------------
foreach y of local Y {
    quietly reghdfe `y' any_mosque lpop, absorb(dist) vce(cluster dist)
    post_row A A2_mosque_only `y' any_mosque osm_mosque "district FE + log pop" _b[any_mosque] ///
        _se[any_mosque] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "placebo"
    foreach s in main_muslim osm_muslim_t geonames_muslim_t {
        quietly reghdfe `y' any_`s' any_mosque lmosq lpop, absorb(dist) vce(cluster dist)
        post_row A A2_horse_race `y' any_`s' `s' "district FE + log pop + mosques" _b[any_`s'] ///
            _se[any_`s'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
        post_row A A2_horse_race `y' any_mosque `s' "district FE + log pop + mosques" _b[any_mosque] ///
            _se[any_mosque] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "mosque coefficient"
        quietly test any_`s' = any_mosque
        post_row A A2_shrine_minus_mosque `y' diff `s' "F test shrine = mosque" ///
            `=_b[any_`s'] - _b[any_mosque]' . . `=e(N)' . cluster_district district "p = `=string(r(p), "%6.4f")'"
    }
}

* ---- A3: distance gradient -------------------------------------------------------------------
gen byte d_own = any_main_muslim
gen byte d_0_8 = !d_own & km_to_main_muslim < 8
gen byte d_8_16 = !d_own & km_to_main_muslim >= 8 & km_to_main_muslim < 16
gen byte d_16_32 = !d_own & km_to_main_muslim >= 16 & km_to_main_muslim < 32
foreach y of local Y {
    quietly reghdfe `y' d_own d_0_8 d_8_16 d_16_32 lpop lmosq, absorb(dist) vce(cluster dist)
    foreach v in d_own d_0_8 d_8_16 d_16_32 {
        post_row A A3_gradient `y' `v' main_muslim "district FE + log pop + mosques; ref >32 km" ///
            _b[`v'] _se[`v'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
    }
}

* ---- A5: heterogeneity -----------------------------------------------------------------------
gen byte any_prominent = n_prominent > 0
gen byte any_minor = any_main_muslim & !any_prominent
capture confirm variable n_auqaf
local has_auqaf = !_rc
if `has_auqaf' {
    gen byte any_auqaf = n_auqaf > 0
    gen byte any_indep = n_indep_muslim > 0 & !any_auqaf
}
foreach y of local Y {
    quietly reghdfe `y' any_prominent any_minor lpop lmosq, absorb(dist) vce(cluster dist)
    foreach v in any_prominent any_minor {
        post_row A A5_prominence `y' `v' main_muslim "district FE + log pop + mosques" _b[`v'] ///
            _se[`v'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
    }
    quietly test any_prominent = any_minor
    post_row A A5_prominent_minus_minor `y' diff main_muslim "F test" `=_b[any_prominent] - _b[any_minor]' ///
        . . `=e(N)' . cluster_district district "p = `=string(r(p), "%6.4f")'"
    if `has_auqaf' {
        quietly reghdfe `y' any_auqaf any_indep any_prominent lpop lmosq, absorb(dist) vce(cluster dist)
        foreach v in any_auqaf any_indep {
            post_row A A5_auqaf `y' `v' main_muslim "district FE + log pop + mosques + prominence" ///
                _b[`v'] _se[`v'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
        }
        quietly test any_auqaf = any_indep
        post_row A A5_auqaf_minus_indep `y' diff main_muslim "F test" `=_b[any_auqaf] - _b[any_indep]' ///
            . . `=e(N)' . cluster_district district "p = `=string(r(p), "%6.4f")'"
    }
}

* ---- A6: Oster delta -------------------------------------------------------------------------
local GEO ""
foreach g in elev_mean_m tri_mean_m dist_river_hr100_km precip_annual_mm temp_mean_c gaez_wheat_rainfed_high {
    capture confirm variable `g'
    if !_rc local GEO `GEO' `g'
}
foreach y of local Y {
    oster_delta `y' any_main_muslim, short(lpop) long(lpop lmosq share_pop_flooded_2010 `GEO') absorb(dist)
    post_row A A6_oster `y' any_main_muslim main_muslim "short: lpop; long: + mosques, flood 2010 `GEO'" ///
        `=r(b_long)' . . . `=r(r_long)' oster_delta district ///
        "delta=`=string(r(delta_exact),"%6.2f")' bstar=`=string(r(bstar_exact),"%9.4f")' (psacalc exact; first-order approx `=string(r(delta),"%6.2f")') b_short=`=string(r(b_short),"%9.4f")' Rmax=`=string(r(rmax),"%5.3f")'"
}

* ---- A7: drop the most populous 1% -----------------------------------------------------------
_pctile pop_kontur_2023, p(99)
local p99 = r(r1)
foreach y of local Y {
    quietly reghdfe `y' any_main_muslim lpop lmosq if pop_kontur_2023 < `p99', absorb(dist) vce(cluster dist)
    post_row A A7_trim_top1pct `y' any_main_muslim main_muslim "district FE + log pop + mosques; pop < p99" ///
        _b[any_main_muslim] _se[any_main_muslim] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
}

postclose `h'
use results/A_local_premium.dta, clear
export delimited using results/A_local_premium.csv, replace
log close
