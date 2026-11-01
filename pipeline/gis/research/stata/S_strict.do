* S_strict.do -- every headline result re-estimated with the judgment layers removed
*
* For Rauf's thesis (31 October 2026): the data must be taken as published, nothing synthetic. The inputs come from
* build_strict_inputs.py, which documents each layer removed:
*   S_A, S_B1, S_D  main-set counts with each place's kind from its own source record, never from the LLM
*                   existence check (strict_hex.csv, strict_district.csv)
*   S_A5            Auqaf matches restricted to exact automatic name scores (strict_hex.csv n_auqaf_exact)
*   S_C             election units with no hand-coded lineage or uncertain seat, 1993-2024 (strict_units.csv)
*   S_F             Form 47 from CSSR's typed compilation only, no name matching (form47_strict.csv)
* Each strict row sits beside the as-built estimate from the same model, so the two can be compared directly.

version 17
clear all
set more off
do _programs.do
capture mkdir results
log using results/S_strict.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/S_strict.dta, replace
global RESULTS `h'

* --------------------------------------------------------------------------- A: hexagons
import delimited using data/strict_hex.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
tempfile sh
save `sh'
import delimited using data/hex.csv, clear asdouble case(preserve) stringcols(1 2 3 4) encoding(utf-8)
merge 1:1 h3_id using `sh', nogen keep(master match)
keep if pop_kontur_2023 > 0 & !missing(pop_kontur_2023) & district_code != ""
encode district_code, gen(dist)
gen double lpop = ln(pop_kontur_2023)
gen double lmosq = ln(1 + n_osm_mosque)
gen byte any_built = n_main_muslim > 0
gen byte any_strict = n_strict_main_muslim > 0
gen byte any_mosque = n_osm_mosque > 0
gen byte any_auqaf_built = n_auqaf > 0
gen byte any_auqaf_exact = n_auqaf_exact > 0
foreach y in ntl_2023_popw rwi_popw dhsms_women_literate private_facilities_per_100k {
    foreach v in built strict {
        quietly reghdfe `y' any_`v' lpop, absorb(dist) vce(cluster dist)
        post_row S S_A1 `y' any_`v' `v' "district FE + log pop" _b[any_`v'] _se[any_`v'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "main set, Muslim; `v'"
        quietly reghdfe `y' any_`v' any_mosque lpop, absorb(dist) vce(cluster dist)
        post_row S S_A2 `y' any_`v' `v' "district FE + log pop + OSM mosque in cell" _b[any_`v'] _se[any_`v'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "placebo model; `v'"
    }
    foreach v in auqaf_built auqaf_exact {
        quietly reghdfe `y' any_`v' any_strict lpop lmosq, absorb(dist) vce(cluster dist)
        post_row S S_A5 `y' any_`v' `v' "district FE + log pop + mosques + any shrine" _b[any_`v'] _se[any_`v'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "Auqaf cell beyond any shrine; `v'"
    }
}

* --------------------------------------------------------------------------- B1, D: districts
import delimited using data/strict_district.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
tempfile sd
save `sd'
import delimited using data/district.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
merge 1:1 district_code using `sd', nogen keep(master match)
encode province_code, gen(prov)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double lmosq = ln(1 + n_osm_mosque)
local GEO ""
foreach g in elev_mean_m tri_mean_m dist_river_hr100_km precip_annual_mm temp_mean_c gaez_wheat_rainfed_high {
    capture confirm variable `g'
    if !_rc local GEO `GEO' `g'
}
gen double lx_built = ln(1 + n_main_muslim)
gen double lx_strict = ln(1 + n_strict_main_muslim)
gen double lh_built = ln(1 + n_main_hindu)
gen double lh_strict = ln(1 + n_strict_main_hindu)
gen double ls_built = ln(1 + n_main_sikh)
gen double ls_strict = ln(1 + n_strict_main_sikh)
foreach y in pslm_hh_own_agri_land pslm_rural_hh_own_agri_land {
    foreach v in built strict {
        foreach spec in base geo {
            local c "lpop larea urban_share"
            if "`spec'" == "geo" local c "lpop larea urban_share lmosq `GEO'"
            quietly regress `y' lx_`v' `c' i.prov, vce(robust)
            quietly summarize lx_`v' if e(sample)
            local sx = r(sd)
            quietly summarize `y' if e(sample)
            local sy = r(sd)
            quietly regress `y' lx_`v' `c' i.prov, vce(robust)
            post_row S S_B1 `y' lx_`v' `v' "province FE + `spec' controls" `=_b[lx_`v']*`sx'/`sy'' ///
                `=_se[lx_`v']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 province "SD units; `v'"
        }
    }
}
* every substitution removed as well: no district given its parent's PSLM value, census population only
foreach y in pslm_hh_own_agri_land pslm_rural_hh_own_agri_land {
    foreach spec in base geo {
        local c "lpop larea urban_share"
        if "`spec'" == "geo" local c "lpop larea urban_share lmosq `GEO'"
        quietly regress `y' lx_strict `c' i.prov if child_pslm == 0 & census_pop == 1, vce(robust)
        quietly summarize lx_strict if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        quietly regress `y' lx_strict `c' i.prov if child_pslm == 0 & census_pop == 1, vce(robust)
        post_row S S_B1 `y' lx_strict strict_nosub "province FE + `spec' controls" `=_b[lx_strict]*`sx'/`sy'' ///
            `=_se[lx_strict]*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 province ///
            "SD units; strict; no parent-valued district; census population"
    }
}
foreach y in literacy mics_reading_skills girls_15_19_ever_married {
    foreach v in built strict {
        quietly regress `y' lh_`v' ls_`v' lx_`v' lpop larea urban_share if province_code == "PK6", vce(robust)
        quietly summarize lh_`v' if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row S S_D `y' lh_`v' `v' "Punjab; joint; lpop larea urban" `=_b[lh_`v']*`sx'/`sy'' ///
            `=_se[lh_`v']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 none "SD units; Hindu temples; `v'"
    }
}

* --------------------------------------------------------------------------- tehsils: census population only
* 278 of 577 tehsils have no 2023 census population matched, so pop_used is Kontur's modelled count there.
import delimited using data/strict_tehsil.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
tempfile st
save `st'
import delimited using data/tehsil.csv, clear asdouble case(preserve) stringcols(1 2 3 4) encoding(utf-8)
merge 1:1 tehsil_code using `st', nogen keep(master match)
encode district_code, gen(dist)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double gaz_pc = n_gazetteer / pop_used * 1e5
foreach s in main_muslim main_hindu main_sikh {
    gen double lx_`s' = ln(1 + n_`s')
}
foreach smp in all census {
    local cond ""
    if "`smp'" == "census" local cond "if census_pop == 1"
    foreach y in literacy literacy_female {
        quietly reghdfe `y' lx_main_hindu lx_main_sikh lx_main_muslim lpop larea urban_share `cond', ///
            absorb(dist) vce(cluster dist)
        quietly summarize lx_main_hindu if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row S S_D_tehsil `y' lx_main_hindu `smp' "tehsils, district FE; lpop larea urban" ///
            `=_b[lx_main_hindu]*`sx'/`sy'' `=_se[lx_main_hindu]*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' ///
            cluster_district district "SD units; `smp' tehsils"
        local cp ""
        if "`smp'" == "census" local cp "& census_pop == 1"
        quietly reghdfe `y' gaz_pc lpop larea urban_share if province_code == "PK6" `cp', absorb(dist) vce(cluster dist)
        quietly summarize gaz_pc if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row S S_B2_tehsil `y' gaz_pc `smp' "Punjab tehsils, district FE; lpop larea urban" ///
            `=_b[gaz_pc]*`sx'/`sy'' `=_se[gaz_pc]*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ///
            "SD units; `smp' tehsils"
    }
}

* --------------------------------------------------------------------------- C: strict election units
import delimited using data/strict_units.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
tempfile su
save `su'
import delimited using data/elections_units.csv, clear asdouble case(preserve) stringcols(1) encoding(utf-8)
merge m:1 unit using `su', nogen keep(master match)
encode unit, gen(uid)
encode province_code, gen(prov)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double lx = ln(1 + n_main_muslim)
bysort uid (year): gen byte first = _n == 1
quietly summarize lx if first
gen double z = (lx - r(mean)) / r(sd)
gen double ba_z = z * inlist(year, 2002, 2008)
gen double p13_z = z * (year >= 2013)
foreach smp in all strict {
    local cond ""
    if "`smp'" == "strict" local cond "if strict == 1"
    foreach y in ss_title_strict vs_barelvi vs_deobandi vs_religious_total {
        capture quietly reghdfe `y' ba_z p13_z c.lpop#i.year c.larea#i.year c.urban_share#i.year i.prov#i.year ///
            `cond', absorb(uid) vce(cluster uid)
        if _rc continue
        local b1 = _b[ba_z]
        local s1 = _se[ba_z]
        local df = e(df_r)
        local N = e(N)
        local r2 = e(r2)
        local G = e(N_clust)
        capture quietly boottest ba_z, reps(9999) weight(webb) seed(20261031) nograph
        local pb = cond(_rc, ., r(p))
        post_row S S_C3 `y' ba_z `smp' "z x (2002|2008); unit + prov x year FE; size x year" `b1' `s1' `df' ///
            `N' `r2' cluster_unit unit_provyear "`smp' units (`G'); wild bootstrap p = `=string(`pb',"%6.4f")'"
    }
    foreach y in vs_barelvi vs_deobandi {
        if "`smp'" == "strict" local cond2 "if year >= 2018 & strict == 1"
        else local cond2 "if year >= 2018"
        quietly reghdfe `y' z lpop larea urban_share `cond2', absorb(prov#year) vce(cluster uid)
        post_row S S_C1 `y' z `smp' "2018+2024; province x year FE; lpop larea urban" _b[z] _se[z] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_unit province_year "`smp' units"
    }
}

* --------------------------------------------------------------------------- F: Form 47 from CSSR only
import delimited using data/form47_strict.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
encode province, gen(prov)
encode district_group, gen(grp)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double lreg = ln(registered)
gen double lx = ln(1 + n_main_muslim)
quietly summarize lx
gen double z = (lx - r(mean)) / r(sd)
foreach y in d_lead_strict abs_d_lead_strict d_top2_strict {
    quietly reghdfe `y' z lpop larea urban_share lreg margin_f47 turnout_f47 seats_in_group, absorb(prov) vce(cluster grp)
    post_row S S_F `y' z cssr_only "province FE + controls" _b[z] _se[z] `=e(df_r)' `=e(N)' `=e(r2)' ///
        cluster_group province "CSSR Form 47 vs revised top two, no name matching"
}

postclose `h'
use results/S_strict.dta, clear
list test outcome source b se p n, sep(0) abbreviate(20)
export delimited using results/S_strict.csv, replace
log close
