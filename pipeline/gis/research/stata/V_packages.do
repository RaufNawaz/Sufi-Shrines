* V_packages.do -- validate the hand-written estimators against the SSC packages
*
* Until 31 October 2026, SSC installs were blocked, so _programs.do carries our own Conley SE (conley_fe)
* and Oster delta (oster_delta, first-order approximation). Rauf allowed the packages on 31 Oct. This file
* re-estimates the headline numbers with them and posts both, side by side:
*   V1  Conley: conley_fe (projected metres, Bartlett) vs acreg (great-circle, Bartlett), B1 and A1
*   V2  Oster:  oster_delta (approximation) vs psacalc (exact root), B1 and A6
*   V3  B3 errors-in-variables IV with ivreghdfe: Kleibergen-Paap F, absorbed province FE
* Packages: acreg 1.1.0, psacalc 2.1, ivreghdfe 1.1.4, ivreg2 4.1.12 (installed 31 Oct 2026).

version 17
clear all
set more off
set maxvar 10000
do _programs.do
capture mkdir results
log using results/V_packages.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/V_packages.dta, replace
global RESULTS `h'

* --------------------------------------------------------------------------- district (B1, B3)
import delimited using data/district.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
encode province_code, gen(prov)
quietly tabulate prov, gen(pd_)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double lmosq = ln(1 + n_osm_mosque)
local GEO ""
foreach g in elev_mean_m tri_mean_m dist_river_hr100_km precip_annual_mm temp_mean_c gaez_wheat_rainfed_high {
    capture confirm variable `g'
    if !_rc local GEO `GEO' `g'
}
foreach s in main_muslim osm_muslim_t geonames_muslim_t {
    gen double lx_`s' = ln(1 + n_`s')
}

foreach y in pslm_hh_own_agri_land pslm_rural_hh_own_agri_land pslm_hh_own_cattle {
    * ---- V1 Conley, same standardisation as zfit in B_D_district.do
    tempvar s zy zx
    quietly regress `y' lx_main_muslim lpop larea urban_share i.prov
    gen byte `s' = e(sample)
    quietly summarize `y' if `s'
    gen double `zy' = (`y' - r(mean)) / r(sd) if `s'
    quietly summarize lx_main_muslim if `s'
    gen double `zx' = (lx_main_muslim - r(mean)) / r(sd) if `s'
    conley_fe `zy' `zx' lpop larea urban_share if `s', fe(prov) xc(cx_m) yc(cy_m) cutoff(100)
    matrix b = r(b)
    matrix V = r(V)
    post_row V V1_conley_own `y' lx_main_muslim main_muslim "B1: province FE + lpop larea urban" ///
        `=b[1,1]' `=sqrt(V[1,1])' . `=r(N)' . conley_100km_own province "conley_fe, projected metres"
    acreg `zy' `zx' lpop larea urban_share if `s', spatial latitude(centroid_lat) longitude(centroid_lon) ///
        dist(100) pfe1(prov) bartlett
    post_row V V1_conley_acreg `y' lx_main_muslim main_muslim "B1: province FE + lpop larea urban" ///
        _b[`zx'] _se[`zx'] . `=e(N)' . conley_100km_acreg province "acreg, great-circle, Bartlett"

    * ---- V2 Oster: own approximation vs psacalc's exact root
    oster_delta `y' lx_main_muslim, short(lpop larea) long(lpop larea urban_share lmosq `GEO') absorb(prov)
    local own = r(delta)
    local rmax = r(rmax)
    quietly regress `y' lx_main_muslim lpop larea urban_share lmosq `GEO' pd_2-pd_7
    psacalc delta lx_main_muslim, mcontrol(lpop larea pd_2-pd_7) rmax(`rmax')
    local exact = r(delta)
    post_row V V2_oster `y' lx_main_muslim main_muslim "B1: short lpop larea; long + urban mosques geo" ///
        `exact' . . . `=e(r2)' psacalc province ///
        "psacalc delta=`=string(`exact',"%8.3f")'; own approx=`=string(`own',"%8.3f")'; Rmax=`=string(`rmax',"%5.3f")'"
    psacalc beta lx_main_muslim, mcontrol(lpop larea pd_2-pd_7) rmax(`rmax') delta(1)
    post_row V V2_oster_beta `y' lx_main_muslim main_muslim "B1: beta* at delta=1" ///
        `=r(beta)' . . . . psacalc province "bias-adjusted beta at delta=1, raw units"
    drop `s' `zy' `zx'

    * ---- V3 B3 with ivreghdfe
    ivreghdfe `y' lpop larea urban_share (lx_osm_muslim_t = lx_geonames_muslim_t), absorb(prov) robust
    post_row V V3_eiv_ivreghdfe `y' lx_osm_muslim_t osm_by_geonames "2SLS, OSM by GeoNames, province FE" ///
        _b[lx_osm_muslim_t] _se[lx_osm_muslim_t] . `=e(N)' . robust province ///
        "KP F=`=string(e(widstat),"%8.2f")'; diagnostic only"
}

* --------------------------------------------------------------------------- hexagons (A1, A6)
import delimited using data/hex.csv, clear asdouble case(preserve) stringcols(1 2 3 4) encoding(utf-8)
keep if pop_kontur_2023 > 0 & !missing(pop_kontur_2023) & district_code != ""
encode district_code, gen(dist)
quietly tabulate dist, gen(dd_)
local ND = r(r)
gen double lpop = ln(pop_kontur_2023)
gen double lmosq = ln(1 + n_osm_mosque)
gen byte any_main_muslim = n_main_muslim > 0
local GEO ""
foreach g in elev_mean_m tri_mean_m dist_river_hr100_km precip_annual_mm temp_mean_c gaez_wheat_rainfed_high {
    capture confirm variable `g'
    if !_rc local GEO `GEO' `g'
}
foreach y in ntl_2023_popw rwi_popw dhsms_women_literate {
    conley_fe `y' any_main_muslim lpop, fe(dist) xc(cx_m) yc(cy_m) cutoff(50)
    matrix b = r(b)
    matrix V = r(V)
    post_row V V1_conley_own `y' any_main_muslim main_muslim "A1: district FE + log pop" ///
        `=b[1,1]' `=sqrt(V[1,1])' . `=r(N)' . conley_50km_own district "conley_fe, projected metres"
    capture noisily acreg `y' any_main_muslim lpop, spatial latitude(lat) longitude(lon) dist(50) ///
        pfe1(dist) bartlett
    if !_rc {
        post_row V V1_conley_acreg `y' any_main_muslim main_muslim "A1: district FE + log pop" ///
            _b[any_main_muslim] _se[any_main_muslim] . `=e(N)' . conley_50km_acreg district "acreg, great-circle, Bartlett"
    }
    else {
        post_row V V1_conley_acreg `y' any_main_muslim main_muslim "A1: district FE + log pop" ///
            . . . . . conley_50km_acreg district "acreg failed, rc=`=_rc' (N x N distance matrix)"
    }

    oster_delta `y' any_main_muslim, short(lpop) long(lpop lmosq share_pop_flooded_2010 `GEO') absorb(dist)
    local own = r(delta)
    local rmax = r(rmax)
    quietly regress `y' any_main_muslim lpop lmosq share_pop_flooded_2010 `GEO' dd_2-dd_`ND'
    psacalc delta any_main_muslim, mcontrol(lpop dd_2-dd_`ND') rmax(`rmax')
    local exact = r(delta)
    post_row V V2_oster `y' any_main_muslim main_muslim "A6: short lpop; long + mosques flood geo" ///
        `exact' . . . `=e(r2)' psacalc district ///
        "psacalc delta=`=string(`exact',"%8.3f")'; own approx=`=string(`own',"%8.3f")'; Rmax=`=string(`rmax',"%5.3f")'"
}

postclose `h'
use results/V_packages.dta, clear
list test outcome b se note, sep(0) abbreviate(20)
export delimited using results/V_packages.csv, replace
log close
