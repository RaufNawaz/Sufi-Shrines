* U_urs.do -- does the urs light up the shrine? A Hijri-drift event study with monthly VIIRS
*
* Data: data/urs_panel.csv (research/urs/build_urs_panel.py). 32 archive shrines whose Events text dates an
* urs (18 by the Hijri calendar), 158 months 2012-01..2025-06, two zones per shrine: the core (within 1 km of the
* pin) and a ring 3-6 km out in the same town.
*
* Identification. y = asinh(monthly mean radiance). Fixed effects:
*   shrine x month          everything the town shares in a month: season, Ramadan, Muharram, Mawlid
*                           illuminations, cloud, sensor and processing changes
*   shrine x zone x calendar month   each zone's own seasonality
*   shrine x zone x year    each zone's own growth
* The coefficient on core x urs_share is the festival's light at the shrine, relative to its town, in the month
* the urs falls in. A Gregorian-dated urs recurs in the same calendar month every year and is absorbed by the
* zone x calendar-month FE: only the Hijri drift identifies it. SEs clustered by shrine (18 or 32 clusters), with
* a wild cluster bootstrap and randomization inference (each Hijri shrine given another's schedule).
*
* U1  core x urs_share, Hijri shrines; and all shrines
* U2  event time: core x 1[urs month + k], k = -3..+3
* U3  randomization inference: the 17 rotations of the Hijri schedules
* U4  heterogeneity: day-precise vs month-precise dates; cloud-free months only

version 17
clear all
set more off
do _programs.do
capture mkdir results
log using results/U_urs.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/U_urs.dta, replace
global RESULTS `h'

import delimited using data/urs_panel.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
encode id, gen(sid)
gen int t = ym(floor(real(ym) / 100), mod(real(ym), 100))
format t %tm
gen byte core = zone == "core"
gen double y = asinh(rad_mean)
gen byte hijri = calendar == "hijri"
gen double cu = core * urs_share
* event-time indicators from the shrine's urs months (urs_any), by month offset
xtset, clear
egen long pz = group(sid zone)
xtset pz t
foreach k in 1 2 3 {
    gen byte lead`k' = F`k'.urs_any
    gen byte lag`k' = L`k'.urs_any
    replace lead`k' = 0 if missing(lead`k')
    replace lag`k' = 0 if missing(lag`k')
    gen double c_lead`k' = core * lead`k'
    gen double c_lag`k' = core * lag`k'
}
gen double c_urs0 = core * urs_any
summarize y urs_share urs_any cf_mean if core

* ---- U1 ----------------------------------------------------------------------------------------
foreach smp in hijri all {
    local cond ""
    if "`smp'" == "hijri" local cond "if hijri"
    quietly reghdfe y cu `cond', absorb(sid#t sid#core#cal_month sid#core#year) vce(cluster sid)
    local b = _b[cu]
    local s = _se[cu]
    local df = e(df_r)
    local N = e(N)
    local G = e(N_clust)
    post_row U U1_urs y cu `smp' "core x urs share; shrine-month, zone-calmonth, zone-year FE" `b' `s' `df' `N' ///
        `=e(r2)' cluster_shrine shrine_month "`G' shrines; asinh radiance"
}
* wild cluster bootstrap on the Hijri sample (18 clusters); boottest needs one absorbed FE, so the shrine x month
* FE is absorbed and the others enter as dummies
quietly reghdfe y cu i.sid#i.core#i.cal_month i.sid#i.core#i.year if hijri, absorb(sid#t) vce(cluster sid)
local bb = _b[cu]
local nn = e(N)
boottest cu, reps(9999) weight(webb) seed(20261101) nograph
post_row U U1_boot y cu hijri "same model, wild cluster bootstrap" `bb' . . `nn' . wild_webb_9999 shrine_month ///
    "boottest p=`=string(r(p),"%6.4f")'; CI [`=string(r(CI)[1,1],"%6.3f")', `=string(r(CI)[1,2],"%6.3f")']"

* ---- U2 event time -------------------------------------------------------------------------------
quietly reghdfe y c_lead3 c_lead2 c_lead1 c_urs0 c_lag1 c_lag2 c_lag3 if hijri, ///
    absorb(sid#t sid#core#cal_month sid#core#year) vce(cluster sid)
foreach v in c_lead3 c_lead2 c_lead1 c_urs0 c_lag1 c_lag2 c_lag3 {
    post_row U U2_event y `v' hijri "core x 1[urs month + k]; same FE" _b[`v'] _se[`v'] `=e(df_r)' `=e(N)' ///
        `=e(r2)' cluster_shrine shrine_month "k from the variable name"
}

* ---- U3 randomization inference: give each Hijri shrine another Hijri shrine's schedule --------------
preserve
keep if hijri & core
keep sid ym urs_share
egen hid = group(sid)
quietly summarize hid
local H = r(max)
drop sid
rename urs_share sched
tempfile sch
save `sch'
restore
keep if hijri
egen hid = group(sid)
local true = .
forvalues k = 0/`=`H'-1' {
    capture drop donor sched cuk
    gen donor = mod(hid - 1 + `k', `H') + 1
    rename hid hid_own
    rename donor hid
    quietly merge m:1 hid ym using `sch', keep(master match) nogen
    rename hid donor
    rename hid_own hid
    replace sched = 0 if missing(sched)
    gen double cuk = core * sched
    quietly reghdfe y cuk, absorb(sid#t sid#core#cal_month sid#core#year) vce(cluster sid)
    local bk`k' = _b[cuk]
    if `k' == 0 local true = _b[cuk]
}
local nge = 0
forvalues k = 0/`=`H'-1' {
    if abs(`bk`k'') >= abs(`true') - 1e-12 local ++nge
}
local ri_p = `nge' / `H'
local placebo ""
forvalues k = 1/`=`H'-1' {
    local placebo "`placebo' `=string(`bk`k'',"%6.3f")'"
}
post_row U U3_ri y cu hijri "randomization inference over `H' schedule rotations" `true' . . . . RI shrine_month ///
    "RI p=`=string(`ri_p',"%5.3f")' (`nge' of `H' as large); placebo b:`placebo'"
drop donor sched cuk

* ---- U4 heterogeneity ---------------------------------------------------------------------------
foreach smp in day month cf {
    if "`smp'" == "cf" local cond "if cf_mean >= 2"
    else local cond `"if precision == "`smp'""'
    quietly reghdfe y cu `cond', absorb(sid#t sid#core#cal_month sid#core#year) vce(cluster sid)
    post_row U U4_het y cu `smp' "Hijri shrines; `smp' subsample" _b[cu] _se[cu] `=e(df_r)' `=e(N)' `=e(r2)' ///
        cluster_shrine shrine_month "`=e(N_clust)' shrines"
}

postclose `h'
use results/U_urs.dta, clear
list test source spec b se p n note, sep(0) abbreviate(16)
export delimited using results/U_urs.csv, replace
log close
