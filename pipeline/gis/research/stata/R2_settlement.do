* R2_settlement.do -- round 2: is the local shrine premium old settlement, and do shrine places grow less?
*
* Round 2's scan (research/explore_round2.py, round2/candidates.csv) found, concordant across archive, DOAM, OSM
* and GeoNames, at hexagon level within district: shrine cells were already more built-up in 1975 and brighter in
* 1992, and have brightened less since. Data: stata/data/hex.csv + hex_history.csv (build_hex_history.py).
*
* H1  pre-determined settlement: shrine presence and GHSL built-up 1975 / 1990, DMSP light 1992
* H2  today's premium net of settlement history: 2023 outcomes on any shrine, with log population, built-up 1975,
*     log GHS population 1975 and DMSP 1992 as controls (all pre-date the outcomes), and with the OSM-mosque
*     placebo; source by source
* H3  growth conditional on the starting level: VIIRS radiance 2013-14 -> 2023-24 (not capped), DMSP 1992 -> 2012
*     on cells far below the cap, GHS population 1975 -> 2000; with and without the starting level, so
*     convergence and a shrine-specific slowdown can be told apart; Auqaf-administered vs other shrines
* District FE throughout; SEs clustered by district; Conley 50 km for the main rows.

version 17
clear all
set more off
do _programs.do
capture mkdir results
log using results/R2_settlement.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/R2_settlement.dta, replace
global RESULTS `h'

import delimited using data/hex_history.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
tempfile hh
save `hh'
import delimited using data/hex.csv, clear asdouble case(preserve) stringcols(1 2 3 4) encoding(utf-8)
keep if pop_kontur_2023 > 0 & !missing(pop_kontur_2023) & district_code != ""
merge 1:1 h3_id using `hh', nogen keep(match)
encode district_code, gen(dist)
gen double lpop = ln(pop_kontur_2023)
gen double lmosq = ln(1 + n_osm_mosque)
gen byte any_mosque = n_osm_mosque > 0
foreach s in main_muslim archive_muslim_t doam_muslim_t osm_muslim_t geonames_muslim_t main_hindu main_saint {
    gen byte any_`s' = n_`s' > 0
}
gen byte any_auqaf = n_auqaf > 0
gen byte any_other = any_main_muslim & !any_auqaf
gen double b75 = asinh(built_1975)
gen double b90 = asinh(built_1990)
gen double lp75 = ln(1 + popghs_1975)
gen double d92 = asinh(dn_1992)
gen double r1314 = asinh(rad_1314)
gen double g_viirs = asinh(rad_2324) - asinh(rad_1314)
gen double g_dmsp = asinh(dn_2012) - asinh(dn_1992) if dmsp_uncapped
gen double g_pop7500 = ln(1 + popghs_2000) - ln(1 + popghs_1975)
local SRC main_muslim archive_muslim_t doam_muslim_t osm_muslim_t geonames_muslim_t
local HIST b75 lp75 d92

* ---- H1 ----------------------------------------------------------------------------------------
foreach y in b75 b90 d92 lp75 {
    foreach s of local SRC {
        quietly reghdfe `y' any_`s' lpop, absorb(dist) vce(cluster dist)
        post_row R2 H1_history `y' any_`s' `s' "district FE + log pop 2023" _b[any_`s'] _se[any_`s'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "settlement before the outcomes"
    }
}

* ---- H2 ----------------------------------------------------------------------------------------
foreach y in ntl_2023_popw rwi_popw dhsms_women_literate private_facilities_per_100k {
    foreach s of local SRC {
        quietly reghdfe `y' any_`s' lpop, absorb(dist) vce(cluster dist)
        post_row R2 H2_base `y' any_`s' `s' "district FE + log pop" _b[any_`s'] _se[any_`s'] `=e(df_r)' `=e(N)' ///
            `=e(r2)' cluster_district district ""
        quietly reghdfe `y' any_`s' lpop `HIST', absorb(dist) vce(cluster dist)
        post_row R2 H2_history `y' any_`s' `s' "+ built 1975, GHS pop 1975, DMSP 1992" _b[any_`s'] _se[any_`s'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
        quietly reghdfe `y' any_`s' any_mosque lpop `HIST', absorb(dist) vce(cluster dist)
        post_row R2 H2_history_mosque `y' any_`s' `s' "+ history + OSM mosque in cell" _b[any_`s'] _se[any_`s'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
    }
    conley_fe `y' any_main_muslim lpop `HIST', fe(dist) xc(cx_m) yc(cy_m) cutoff(50)
    matrix b = r(b)
    matrix V = r(V)
    post_row R2 H2_history `y' any_main_muslim main_muslim "+ history; Conley 50 km" `=b[1,1]' `=sqrt(V[1,1])' ///
        . `=r(N)' . conley_50km district ""
    oster_delta `y' any_main_muslim, short(lpop) long(lpop `HIST' lmosq) absorb(dist)
    post_row R2 H2_oster `y' any_main_muslim main_muslim "short lpop; long + history + mosques" `=r(b_long)' ///
        . . . `=r(r_long)' oster_delta district "delta=`=string(r(delta_exact),"%6.2f")' (psacalc exact)"
}

* ---- H3 ----------------------------------------------------------------------------------------
foreach y in g_viirs g_dmsp g_pop7500 {
    local start ""
    if "`y'" == "g_viirs" local start r1314
    if "`y'" == "g_dmsp" local start d92
    if "`y'" == "g_pop7500" local start lp75
    foreach s of local SRC {
        quietly reghdfe `y' any_`s' lpop, absorb(dist) vce(cluster dist)
        post_row R2 H3_growth `y' any_`s' `s' "district FE + log pop" _b[any_`s'] _se[any_`s'] `=e(df_r)' ///
            `=e(N)' `=e(r2)' cluster_district district "unconditional"
        quietly reghdfe `y' any_`s' `start' lpop b75, absorb(dist) vce(cluster dist)
        post_row R2 H3_growth_cond `y' any_`s' `s' "+ starting level + built 1975" _b[any_`s'] _se[any_`s'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "conditional on the start"
    }
    quietly reghdfe `y' any_auqaf any_other `start' lpop b75, absorb(dist) vce(cluster dist)
    foreach v in any_auqaf any_other {
        post_row R2 H3_auqaf `y' `v' main_muslim "Auqaf vs other Muslim shrines; + start + built 1975" _b[`v'] ///
            _se[`v'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ""
    }
    quietly test any_auqaf = any_other
    post_row R2 H3_auqaf_minus `y' diff main_muslim "Auqaf minus other, F test" `=_b[any_auqaf]-_b[any_other]' ///
        . . `=e(N)' . F district "p = `=string(r(p),"%6.4f")'"
}

* ---- H4: shrine cells' population grew faster 1975 -> 2000 given their start (H3); is it the shrine? -----
* Placebo: a mosque in the cell (every old settlement node has one); tehsil FE; Conley; the two observed
* sub-periods 1975-1990 and 1990-2000; GHS-POP is the JRC's census-based disaggregation onto built-up, so the
* built-up change itself (observed, Landsat) is the check that does not rest on that modelling.
gen double g_pop7590 = ln(1 + popghs_1990) - ln(1 + popghs_1975)
gen double g_pop9000 = ln(1 + popghs_2000) - ln(1 + popghs_1990)
gen double g_built7500 = asinh(built_2000) - asinh(built_1975)
encode tehsil_code, gen(teh)
foreach y in g_pop7500 g_pop7590 g_pop9000 g_built7500 {
    local st lp75
    if "`y'" == "g_pop9000" local st "lp75 lp90"
    if "`y'" == "g_built7500" local st b75
    capture gen double lp90 = ln(1 + popghs_1990)
    foreach s of local SRC {
        quietly reghdfe `y' any_`s' any_mosque `st' b75 lpop, absorb(dist) vce(cluster dist)
        post_row R2 H4_mosque `y' any_`s' `s' "+ start + built 1975 + OSM mosque; district FE" _b[any_`s'] ///
            _se[any_`s'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "mosque b=`=string(_b[any_mosque],"%6.3f")'"
    }
    quietly reghdfe `y' any_main_muslim any_mosque `st' b75 lpop, absorb(teh) vce(cluster dist)
    post_row R2 H4_tehsil `y' any_main_muslim main_muslim "+ start + built 1975 + mosque; tehsil FE" ///
        _b[any_main_muslim] _se[any_main_muslim] `=e(df_r)' `=e(N)' `=e(r2)' cluster_district tehsil ""
    conley_fe `y' any_main_muslim any_mosque `st' b75 lpop, fe(dist) xc(cx_m) yc(cy_m) cutoff(50)
    matrix b = r(b)
    matrix V = r(V)
    post_row R2 H4_conley `y' any_main_muslim main_muslim "+ start + built 1975 + mosque; Conley 50 km" ///
        `=b[1,1]' `=sqrt(V[1,1])' . `=r(N)' . conley_50km district ""
}

* ---- H5: are B1 (landlessness) and D (Punjab temples) settlement history too? (district level) ------------
import delimited using data/district_history.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
tempfile dh
save `dh'
import delimited using data/district.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
merge 1:1 district_code using `dh', nogen keep(master match)
encode province_code, gen(prov)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double b75 = asinh(built_1975)
gen double lp75 = ln(popghs_1975)
gen double d92 = asinh(dn_1992)
local DH b75 lp75 d92
foreach s in main_muslim main_hindu main_sikh osm_muslim_t geonames_muslim_t archive_muslim_t doam_muslim_t {
    gen double lx_`s' = ln(1 + n_`s')
}
foreach y in pslm_hh_own_agri_land pslm_rural_hh_own_agri_land {
    foreach s in main_muslim archive_muslim_t doam_muslim_t osm_muslim_t geonames_muslim_t {
        foreach spec in base history {
            local c "lpop larea urban_share"
            if "`spec'" == "history" local c "lpop larea urban_share `DH'"
            quietly regress `y' lx_`s' `c' i.prov, vce(robust)
            quietly summarize lx_`s' if e(sample)
            local sx = r(sd)
            quietly summarize `y' if e(sample)
            local sy = r(sd)
            quietly regress `y' lx_`s' `c' i.prov, vce(robust)
            post_row R2 H5_B1_`spec' `y' lx_`s' `s' "province FE + lpop larea urban`=cond("`spec'"=="history"," + built75 pop75 dn92","")'" ///
                `=_b[lx_`s']*`sx'/`sy'' `=_se[lx_`s']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 province "SD units"
        }
    }
}
foreach y in literacy mics_reading_skills girls_15_19_ever_married {
    foreach spec in base history {
        local c "lpop larea urban_share"
        if "`spec'" == "history" local c "lpop larea urban_share `DH'"
        quietly regress `y' lx_main_hindu lx_main_sikh lx_main_muslim `c' if province_code == "PK6", vce(robust)
        quietly summarize lx_main_hindu if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row R2 H5_D_`spec' `y' lx_main_hindu main_hindu "Punjab; joint`=cond("`spec'"=="history"," + built75 pop75 dn92","")'" ///
            `=_b[lx_main_hindu]*`sx'/`sy'' `=_se[lx_main_hindu]*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 none "SD units"
    }
}

postclose `h'
use results/R2_settlement.dta, clear
export delimited using results/R2_settlement.csv, replace
log close
