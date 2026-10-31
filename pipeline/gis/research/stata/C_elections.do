* C_elections.do -- Design C: shrines and votes (National Assembly, 1993-2024, 58 stable units)
*
* Data: data/elections_units.csv (build_election_units.py): one row per stable unit x election, the unit
* being the union of every district group the results use from 1993 on, with shrine counts and
* controls summed over its member districts.
*
* Treatment intensity: z = standardised log(1 + Muslim shrines), main set (archive + DOAM); robustness
* with OSM, GeoNames, saints' shrines.
*
* C1  Religious-party vote shares, year by year: Barelvi parties (TLP, JUP, Sunni Tehreek...) and
*     Deobandi parties (JUI factions); MMA in 2002/2008. Province FE, size and urban controls, HC1.
* C2  Event study: y_ut = a_u + g_pt + sum_t b_t z_u 1[year=t] + size x year + e, base 1997 (the last
*     election before the 2002 graduation requirement for candidates, in force for 2002 and 2008 and
*     struck down in April 2008). SEs clustered by unit (58 clusters) and wild-cluster bootstrap p.
* C3  Diff-in-diff: z x 1[2002 or 2008] and z x 1[2013+], same FE; boottest (Webb, 9,999 reps).
*     The shock is national, the intensity is shrine density: identification comes from parallel
*     trends in high- and low-shrine units, which C2's pre-period (1993) tests.

version 17
clear all
set more off
do _programs.do
capture mkdir results
log using results/C_elections.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/C_elections.dta, replace
global RESULTS `h'

import delimited using data/elections_units.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
encode unit, gen(uid)
encode province_code, gen(prov)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
foreach s in main_muslim main_saint osm_muslim_t geonames_muslim_t main_hindu {
    gen double lx_`s' = ln(1 + n_`s')
    * standardise across units (one value per unit)
    bysort uid (year): gen byte first_`s' = _n == 1
    quietly summarize lx_`s' if first_`s'
    gen double z_`s' = (lx_`s' - r(mean)) / r(sd)
    drop first_`s'
}
gen byte ba = inlist(year, 2002, 2008)
gen byte post13 = year >= 2013
foreach v of varlist ss_* vs_* turnout enp_votes {
    capture confirm numeric variable `v'
    if _rc continue
}
* vs_mma exists only where the MMA stood (2002, 2008, 2018): no within-unit variation to use in C2/C3
local Y ss_title_strict ss_title_broad vs_religious_total vs_deobandi vs_barelvi turnout enp_votes ///
    vs_independent vs_ppp_family vs_pml_all

* ---- C1: cross sections ----------------------------------------------------------------------
foreach y in vs_barelvi vs_deobandi vs_religious_total vs_mma ss_title_strict turnout {
    foreach t in 1993 1997 2002 2008 2013 2018 2024 {
        quietly count if year == `t' & !missing(`y')
        if r(N) < 30 continue
        quietly summarize `y' if year == `t'
        if r(sd) == 0 continue
        quietly regress `y' z_main_muslim lpop larea urban_share i.prov if year == `t', vce(robust)
        post_row C C1_cross `y' z_main_muslim main_muslim "`t'; province FE + lpop larea urban" ///
            _b[z_main_muslim] _se[z_main_muslim] `=e(df_r)' `=e(N)' `=e(r2)' HC1 province "raw share per SD"
    }
}
* pooled TLP era, every source
foreach s in main_muslim main_saint osm_muslim_t geonames_muslim_t main_hindu {
    foreach y in vs_barelvi vs_deobandi {
        quietly reghdfe `y' z_`s' lpop larea urban_share if year >= 2018, absorb(prov#year) vce(cluster uid)
        post_row C C1_tlp_era `y' z_`s' `s' "2018+2024; province x year FE; lpop larea urban" ///
            _b[z_`s'] _se[z_`s'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_unit province_year ""
    }
}

* ---- C2: event study -------------------------------------------------------------------------
foreach t in 1993 2002 2008 2013 2018 2024 {
    gen double ev`t' = z_main_muslim * (year == `t')
}
foreach y of local Y {
    quietly count if !missing(`y')
    if r(N) < 100 continue
    capture quietly reghdfe `y' ev1993 ev2002 ev2008 ev2013 ev2018 ev2024 c.lpop#i.year c.larea#i.year ///
        c.urban_share#i.year, absorb(uid prov#year) vce(cluster uid)
    if _rc continue
    foreach t in 1993 2002 2008 2013 2018 2024 {
        post_row C C2_event `y' ev`t' main_muslim "unit + province x year FE; size x year; base 1997" ///
            _b[ev`t'] _se[ev`t'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_unit unit_provyear ""
    }
}

* ---- C3: diff-in-diff with wild bootstrap ------------------------------------------------------
foreach s in main_muslim main_saint osm_muslim_t geonames_muslim_t {
    gen double ba_`s' = z_`s' * ba
    gen double p13_`s' = z_`s' * post13
    foreach y of local Y {
        quietly count if !missing(`y')
        if r(N) < 100 continue
        * boottest accepts only one absorbed FE after reghdfe: province x year enters as dummies
        capture quietly reghdfe `y' ba_`s' p13_`s' c.lpop#i.year c.larea#i.year c.urban_share#i.year ///
            i.prov#i.year, absorb(uid) vce(cluster uid)
        if _rc continue
        local b1 = _b[ba_`s']
        local s1 = _se[ba_`s']
        local b2 = _b[p13_`s']
        local s2 = _se[p13_`s']
        local df = e(df_r)
        local N = e(N)
        local r2 = e(r2)
        capture quietly boottest ba_`s', reps(9999) weight(webb) seed(20261031) nograph
        local pb1 = cond(_rc, ., r(p))
        capture quietly boottest p13_`s', reps(9999) weight(webb) seed(20261031) nograph
        local pb2 = cond(_rc, ., r(p))
        post_row C C3_did_ba `y' ba_`s' `s' "z x (2002|2008); unit + prov x year FE; size x year" ///
            `b1' `s1' `df' `N' `r2' cluster_unit unit_provyear "wild bootstrap p = `=string(`pb1',"%6.4f")'"
        post_row C C3_did_post13 `y' p13_`s' `s' "z x (2013+); unit + prov x year FE; size x year" ///
            `b2' `s2' `df' `N' `r2' cluster_unit unit_provyear "wild bootstrap p = `=string(`pb2',"%6.4f")'"
    }
}

postclose `h'
use results/C_elections.dta, clear
export delimited using results/C_elections.csv, replace
log close
