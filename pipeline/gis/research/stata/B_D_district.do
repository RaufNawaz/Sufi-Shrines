* B_D_district.do -- Designs B (land and literacy) and D (partition legacy), district and tehsil
*
* B1  Saints' shrines and landlessness. Round 1: districts with more Muslim shrines have fewer
*     households owning agricultural land, with the same sign in OSM (wealth-biased) and GeoNames
*     (poverty-biased). Here: every source, HC1 and Conley 100 km, Oster delta, and the bracket the
*     two opposite biases give. Outcomes and regressors standardised (SD units) in each sample.
* B2  Malik and Mirza's literacy result, in Punjab: colonial gazetteer shrines (WP 30, App. 1) per
*     100k people today, tehsils compared within their district, and districts within Punjab.
*     (They divide by 1931 population, which we do not have; noted on every row.)
* B3  Errors-in-variables IV: GeoNames' count as an instrument for OSM's. Valid only if the two
*     sources' errors are independent of each other and of the outcome; they are not (their biases run
*     opposite ways in wealth), so this is reported as a diagnostic, not as the estimate.
* D   Partition legacy: Hindu temples and Sikh gurdwaras (archive + DOAM) and literacy, child
*     marriage. In Punjab almost every Hindu and Sikh left in 1947, so temple density there measures
*     pre-1947 non-Muslim presence; nationally, today's Hindu population share is controlled.

version 17
clear all
set more off
do _programs.do
capture mkdir results
log using results/B_D_district.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/B_D_district.dta, replace
global RESULTS `h'

* --------------------------------------------------------------------------- district
import delimited using data/district.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
encode province_code, gen(prov)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double lmosq = ln(1 + n_osm_mosque)
local GEO ""
foreach g in elev_mean_m tri_mean_m dist_river_hr100_km precip_annual_mm temp_mean_c gaez_wheat_rainfed_high {
    capture confirm variable `g'
    if !_rc local GEO `GEO' `g'
}
di "geography controls: `GEO'"
foreach s in main_muslim main_saint main_hindu main_sikh archive_muslim_t doam_muslim_t osm_muslim_t ///
    geonames_muslim_t wikidata_muslim_t final_muslim_t {
    gen double lx_`s' = ln(1 + n_`s')
}

local LAND pslm_hh_own_agri_land pslm_rural_hh_own_agri_land pslm_hh_own_cattle
local LIT literacy literacy_female literacy_male youth_literacy_female_15_24 youth_literacy_male_15_24 ///
    never_attended_school mics_reading_skills
local GEN girls_15_19_ever_married women_20_24_ever_married nns_married_before_18

capture program drop zfit
program define zfit
    * zfit test design y x "controls" spec ; standardises y and x on the estimation sample
    args design test y x controls spec
    tempvar zy zx s
    quietly regress `y' `x' `controls' i.prov
    gen byte `s' = e(sample)
    quietly summarize `y' if `s'
    gen double `zy' = (`y' - r(mean)) / r(sd) if `s'
    quietly summarize `x' if `s'
    gen double `zx' = (`x' - r(mean)) / r(sd) if `s'
    quietly regress `zy' `zx' `controls' i.prov, vce(robust)
    post_row `design' `test' `y' `x' "`=subinstr("`x'","lx_","",1)'" "`spec'" _b[`zx'] _se[`zx'] ///
        `=e(df_r)' `=e(N)' `=e(r2)' HC1 province ""
    conley_fe `zy' `zx' `controls' if `s', fe(prov) xc(cx_m) yc(cy_m) cutoff(100)
    matrix b = r(b)
    matrix V = r(V)
    post_row `design' `test' `y' `x' "`=subinstr("`x'","lx_","",1)'" "`spec'" `=b[1,1]' ///
        `=sqrt(V[1,1])' . `=r(N)' . conley_100km province ""
end

* ---- B1 land, every source ------------------------------------------------------------------
foreach y of local LAND {
    foreach s in main_muslim main_saint archive_muslim_t doam_muslim_t osm_muslim_t geonames_muslim_t ///
        wikidata_muslim_t final_muslim_t {
        zfit B B1_land `y' lx_`s' "lpop larea urban_share" "province FE + lpop larea urban"
    }
    zfit B B1_land_geo `y' lx_main_muslim "lpop larea urban_share lmosq `GEO'" ///
        "province FE + lpop larea urban mosques geography"
    oster_delta `y' lx_main_muslim, short(lpop larea) long(lpop larea urban_share lmosq `GEO') absorb(prov)
    post_row B B1_oster `y' lx_main_muslim main_muslim "short lpop larea; long + urban mosques geo" ///
        `=r(b_long)' . . . `=r(r_long)' oster_delta province ///
        "delta=`=string(r(delta_exact),"%6.2f")' bstar=`=string(r(bstar_exact),"%9.4f")' (psacalc exact; first-order approx `=string(r(delta),"%6.2f")') b_short=`=string(r(b_short),"%9.4f")'"
}

* ---- B3 errors-in-variables IV (diagnostic) --------------------------------------------------
foreach y of local LAND {
    quietly ivregress 2sls `y' lpop larea urban_share i.prov (lx_osm_muslim_t = lx_geonames_muslim_t), vce(robust)
    post_row B B3_eiv_iv `y' lx_osm_muslim_t osm_by_geonames "2SLS, OSM instrumented by GeoNames" ///
        _b[lx_osm_muslim_t] _se[lx_osm_muslim_t] . `=e(N)' . robust province "raw units; diagnostic only"
    quietly estat firststage
    matrix F = r(singleresults)
    post_row B B3_first_stage `y' lx_geonames_muslim_t osm_by_geonames "first-stage F" `=F[1,4]' . . `=e(N)' . F province ""
}

* ---- D partition legacy -------------------------------------------------------------------
foreach y in `LIT' `GEN' {
    * jointly: Hindu, Sikh, Muslim sites, so each is net of the others
    quietly regress `y' lx_main_hindu lx_main_sikh lx_main_muslim lpop larea urban_share share_hindu_all i.prov, vce(robust)
    foreach v in lx_main_hindu lx_main_sikh lx_main_muslim {
        quietly summarize `v' if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row D D_national `y' `v' "`=subinstr("`v'","lx_","",1)'" ///
            "joint; province FE + lpop larea urban + Hindu share today" `=_b[`v']*`sx'/`sy'' ///
            `=_se[`v']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 province "SD units"
    }
    quietly regress `y' lx_main_hindu lx_main_sikh lx_main_muslim lpop larea urban_share if province_code == "PK6", vce(robust)
    if e(N) >= 20 {
        foreach v in lx_main_hindu lx_main_sikh lx_main_muslim {
            quietly summarize `v' if e(sample)
            local sx = r(sd)
            quietly summarize `y' if e(sample)
            local sy = r(sd)
            post_row D D_punjab `y' `v' "`=subinstr("`v'","lx_","",1)'" "Punjab districts; lpop larea urban" ///
                `=_b[`v']*`sx'/`sy'' `=_se[`v']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 none "SD units"
        }
    }
}

* ---- D2 Punjab: is it the north-south divide? location, language, and source by source -------
foreach s in archive_hindu_t doam_hindu_t osm_hindu_t archive_muslim_t doam_muslim_t osm_muslim_t geonames_muslim_t {
    capture gen double lx_`s' = ln(1 + n_`s')
}
foreach y in literacy literacy_female literacy_male mics_reading_skills girls_15_19_ever_married ///
    women_20_24_ever_married never_attended_school {
    quietly regress `y' lx_main_hindu lx_main_sikh lx_main_muslim lpop larea urban_share cx_m cy_m ///
        lang_saraiki lang_punjabi `GEO' if province_code == "PK6", vce(robust)
    foreach v in lx_main_hindu lx_main_muslim {
        quietly summarize `v' if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row D D_punjab_geo `y' `v' "`=subinstr("`v'","lx_","",1)'" ///
            "Punjab; + easting northing Saraiki Punjabi geo" `=_b[`v']*`sx'/`sy'' `=_se[`v']*`sx'/`sy'' ///
            `=e(df_r)' `=e(N)' `=e(r2)' HC1 none "SD units"
    }
    foreach src in archive doam osm {
        local hv lx_`src'_hindu_t
        local mv lx_`src'_muslim_t
        quietly regress `y' `hv' `mv' lpop larea urban_share if province_code == "PK6", vce(robust)
        foreach v in `hv' `mv' {
            quietly summarize `v' if e(sample)
            local sx = r(sd)
            quietly summarize `y' if e(sample)
            local sy = r(sd)
            post_row D D_punjab_src `y' `v' "`=subinstr("`v'","lx_","",1)'" "Punjab; one source; lpop larea urban" ///
                `=_b[`v']*`sx'/`sy'' `=_se[`v']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 none "SD units"
        }
    }
}

* ---- B2 Malik-Mirza, Punjab districts ---------------------------------------------------------
gen double gaz_pc = n_gazetteer / pop_used * 1e5
foreach y of local LIT {
    quietly regress `y' gaz_pc lpop larea urban_share if province_code == "PK6", vce(robust)
    if e(N) >= 20 {
        quietly summarize gaz_pc if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row B B2_mm_district `y' gaz_pc gazetteer "Punjab districts; lpop larea urban" ///
            `=_b[gaz_pc]*`sx'/`sy'' `=_se[gaz_pc]*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' HC1 none ///
            "SD units; per 100k of 2023 pop (M-M use 1931)"
    }
}

* --------------------------------------------------------------------------- tehsil (B2, D within district)
import delimited using data/tehsil.csv, clear asdouble case(preserve) stringcols(1 2 3 4) encoding(utf-8)
encode district_code, gen(dist)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double gaz_pc = n_gazetteer / pop_used * 1e5
gen double lgaz = ln(1 + n_gazetteer)
foreach s in main_muslim main_hindu main_sikh {
    gen double lx_`s' = ln(1 + n_`s')
}
foreach y in literacy literacy_female literacy_male youth_literacy_female_15_24 literacy_gender_gap ///
    never_attended_school out_of_school_5_16_female {
    foreach x in gaz_pc lgaz {
        capture quietly reghdfe `y' `x' lpop larea urban_share if province_code == "PK6", absorb(dist) vce(cluster dist)
        if !_rc & e(N) >= 30 {
            quietly summarize `x' if e(sample)
            local sx = r(sd)
            quietly summarize `y' if e(sample)
            local sy = r(sd)
            post_row B B2_mm_tehsil `y' `x' gazetteer "Punjab tehsils, district FE; lpop larea urban" ///
                `=_b[`x']*`sx'/`sy'' `=_se[`x']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district ///
                "SD units; M-M divide by 1931 pop"
        }
    }
    quietly reghdfe `y' lx_main_hindu lx_main_sikh lx_main_muslim lpop larea urban_share, absorb(dist) vce(cluster dist)
    foreach v in lx_main_hindu lx_main_sikh lx_main_muslim {
        quietly summarize `v' if e(sample)
        local sx = r(sd)
        quietly summarize `y' if e(sample)
        local sy = r(sd)
        post_row D D_tehsil `y' `v' "`=subinstr("`v'","lx_","",1)'" "tehsils, district FE; lpop larea urban" ///
            `=_b[`v']*`sx'/`sy'' `=_se[`v']*`sx'/`sy'' `=e(df_r)' `=e(N)' `=e(r2)' cluster_district district "SD units"
    }
}

postclose `h'
use results/B_D_district.dta, clear
export delimited using results/B_D_district.csv, replace
log close
