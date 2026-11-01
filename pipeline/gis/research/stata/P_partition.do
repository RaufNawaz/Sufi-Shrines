* P_partition.do -- finding D as a partition design: who left in 1947, who came, and today's schooling
*
* Finding D: Punjab districts with more Hindu temples (archive + DOAM) read better and marry girls later today, and
* this survives settlement history (R2_settlement.do H5). Temples are a trace of the pre-1947 Hindu and Sikh
* population that left at partition. Data (research/partition/, transcribed from the census scans, 209 checks):
*   1931  Census of India, Table XVI (religion) by district and state, mapped to modern districts through tahsil
*         headquarters (non_muslim_share_1931, hindu_sikh_share_1931)
*   1951  Census of Pakistan, Table 19-A: Muhajirs (refugees) as a share of each district's population (Punjab)
* After Bharadwaj, Khwaja and Mian (2008): the exodus share measures the shock, the refugee share the inflow.
*
* P1  do temples measure who left? temple counts on the 1931 Hindu+Sikh share (validation; every temple source)
* P2  reduced form: today's outcomes on the 1931 non-Muslim share, + size, urban, settlement history
* P3  horse race: temples and the 1931 share together. Do temples matter beyond the people who left?
* P4  the inflow: outcomes on the 1951 Muhajir share; first stage Muhajir share on the 1931 share; 2SLS with the
*     1931 share as instrument (ivreghdfe, Kleibergen-Paap F). The exclusion (the exodus affects today's schooling
*     only through who replaced the leavers) is an assumption: Hindu commercial capital and schools left too.
* Punjab districts (36). Several modern districts share one 1931 parent, so SEs are clustered by the 1931 unit
* (~19 clusters) with a wild cluster bootstrap; HC1 reported alongside. Outcomes and regressors in SD units.

version 17
clear all
set more off
do _programs.do
capture mkdir results
log using results/P_partition.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/P_partition.dta, replace
global RESULTS `h'

import delimited using ../partition/modern_district_partition.csv, clear asdouble case(preserve) ///
    stringcols(1 2 3 5 6 7 8 9 16) encoding(utf-8)
keep district_code primary_1931 non_muslim_share_1931 hindu_sikh_share_1931 hindu_share_1931 sikh_share_1931 ///
    muhajir_share_1951 share_usable
tempfile part
save `part'
import delimited using data/district_history.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
tempfile dh
save `dh'
import delimited using data/district.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
merge 1:1 district_code using `dh', nogen keep(master match)
merge 1:1 district_code using `part', nogen keep(master match)
keep if province_code == "PK6"
encode primary_1931, gen(u31)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double b75 = asinh(built_1975)
gen double lp75 = ln(popghs_1975)
gen double d92 = asinh(dn_1992)
foreach s in main_hindu main_sikh main_muslim archive_hindu_t doam_hindu_t osm_hindu_t {
    capture gen double lx_`s' = ln(1 + n_`s')
}
* standardise on the Punjab sample
foreach v in non_muslim_share_1931 hindu_sikh_share_1931 muhajir_share_1951 lx_main_hindu lx_archive_hindu_t ///
    lx_doam_hindu_t lx_osm_hindu_t literacy literacy_female literacy_male mics_reading_skills ///
    girls_15_19_ever_married never_attended_school {
    quietly summarize `v'
    gen double z_`v' = (`v' - r(mean)) / r(sd)
}
count
summarize non_muslim_share_1931 muhajir_share_1951 lx_main_hindu
local C lpop larea urban_share
local H b75 lp75 d92
local Y literacy literacy_female literacy_male mics_reading_skills girls_15_19_ever_married never_attended_school

capture program drop fit2
program define fit2
    * fit2 test y x "controls" spec : HC1, cluster by 1931 unit, wild bootstrap
    args test y x controls spec
    quietly regress z_`y' `x' `controls', vce(robust)
    post_row P `test' `y' `x' "`=subinstr("`x'","z_","",1)'" "`spec'" _b[`x'] _se[`x'] `=e(df_r)' `=e(N)' ///
        `=e(r2)' HC1 none "SD units"
    quietly regress z_`y' `x' `controls', vce(cluster u31)
    local b = _b[`x']
    local s = _se[`x']
    local G = e(N_clust)
    local N = e(N)
    capture boottest `x', reps(9999) weight(webb) seed(20261101) nograph
    local pb = cond(_rc, ., r(p))
    post_row P `test' `y' `x' "`=subinstr("`x'","z_","",1)'" "`spec'" `b' `s' `=`G'-1' `N' . cluster_1931 ///
        none "`G' clusters; wild bootstrap p=`=string(`pb',"%6.4f")'"
end

* ---- P1: do temples measure who left? ------------------------------------------------------------------
foreach t in lx_main_hindu lx_archive_hindu_t lx_doam_hindu_t lx_osm_hindu_t {
    quietly regress z_`t' z_hindu_sikh_share_1931 `C', vce(cluster u31)
    post_row P P1_validation `t' z_hindu_sikh_share_1931 hindu_sikh_1931 "temples on the 1931 Hindu+Sikh share; size, urban" ///
        _b[z_hindu_sikh_share_1931] _se[z_hindu_sikh_share_1931] `=e(N_clust)-1' `=e(N)' `=e(r2)' cluster_1931 none ///
        "SD units; `=e(N_clust)' clusters"
}
quietly correlate lx_main_hindu hindu_sikh_share_1931
post_row P P1_corr lx_main_hindu hindu_sikh_share_1931 hindu_sikh_1931 "raw correlation" `=r(rho)' . . `=r(N)' . corr none ""

* ---- P2 reduced form; P3 horse race; P4 the inflow -------------------------------------------------------
foreach y of local Y {
    fit2 P2_exodus `y' z_non_muslim_share_1931 "`C'" "1931 non-Muslim share; size, urban"
    fit2 P2_exodus_hist `y' z_non_muslim_share_1931 "`C' `H'" "+ settlement history"
    fit2 P3_temples `y' z_lx_main_hindu "z_non_muslim_share_1931 `C' `H'" "temples, net of the 1931 share + history"
    fit2 P3_share `y' z_non_muslim_share_1931 "z_lx_main_hindu `C' `H'" "1931 share, net of temples + history"
    fit2 P4_inflow `y' z_muhajir_share_1951 "`C' `H'" "1951 Muhajir share; size, urban, history"
}
quietly regress z_muhajir_share_1951 z_non_muslim_share_1931 `C' `H', vce(cluster u31)
post_row P P4_first z_muhajir_share_1951 z_non_muslim_share_1931 non_muslim_1931 "first stage: Muhajir 1951 on 1931 share" ///
    _b[z_non_muslim_share_1931] _se[z_non_muslim_share_1931] `=e(N_clust)-1' `=e(N)' `=e(r2)' cluster_1931 none ""
foreach y of local Y {
    capture quietly ivreghdfe z_`y' `C' `H' (z_muhajir_share_1951 = z_non_muslim_share_1931), noabsorb cluster(u31)
    if !_rc {
        post_row P P4_iv `y' z_muhajir_share_1951 muhajir_1951 "2SLS: Muhajir share instrumented by 1931 share" ///
            _b[z_muhajir_share_1951] _se[z_muhajir_share_1951] `=e(N_clust)-1' `=e(N)' . cluster_1931 none ///
            "KP F=`=string(e(widstat),"%6.2f")'; exclusion is an assumption"
    }
}

* ---- P5: is the temple correlation documentation? -----------------------------------------------------
* P1-P3: temple counts do not track the 1931 Hindu+Sikh share, and the 1931 share predicts nothing today. If temples
* are counted where heritage gets documented, and documentation follows literacy, causation runs backwards. Hold
* documentation effort fixed: DOAM's monuments of every kind (it lists Muslim tombs, mosques, forts alike) and
* OSM's mapped places of worship (mosques, the mapping-effort placebo).
gen double ldoam_all = ln(1 + n_doam)
gen double lmosq = ln(1 + n_osm_mosque)
foreach y of local Y {
    fit2 P5_temples_doc `y' z_lx_main_hindu "z_non_muslim_share_1931 ldoam_all lmosq `C' `H'" ///
        "temples net of 1931 share, DOAM monuments, OSM mosques, history"
    fit2 P5_temples_doc_arch `y' z_lx_archive_hindu_t "z_non_muslim_share_1931 ldoam_all lmosq `C' `H'" ///
        "archive temples only, same controls"
}
quietly regress ldoam_all literacy `C', vce(robust)
post_row P P5_doam_literacy ldoam_all literacy doam_all "DOAM monuments (all kinds) on literacy; size, urban" ///
    _b[literacy] _se[literacy] `=e(df_r)' `=e(N)' `=e(r2)' HC1 none "is documentation denser where literacy is higher?"

postclose `h'
use results/P_partition.dta, clear
list test outcome source setype b se p n note, sep(0) abbreviate(14)
export delimited using results/P_partition.csv, replace
log close
