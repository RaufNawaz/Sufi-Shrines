* U_urs.do -- does the urs light up the shrine? A Hijri-drift event study with monthly VIIRS
*
* Data: data/urs_panel.csv (research/urs/build_urs_panel.py). Units are places of the verified database with an urs
* date from either of two published sources: the archive's Events texts, and the Punjab and Sindh Auqaf
* departments' urs calendars (research/urs/README_auqaf_urs.md). 158 months 2012-01..2025-06; two zones per shrine:
* the core (within 1 km of the point) and a ring 3-6 km out in the same town.
*
* Identification. y = asinh(monthly mean radiance). Fixed effects:
*   shrine x month                   everything the town shares that month: season, Ramadan, Muharram, Mawlid
*                                    illuminations, cloud, sensor and processing changes
*   shrine x zone x calendar month   each zone's own seasonality
*   shrine x zone x year             each zone's own growth
* The coefficient on core x urs_share is the festival's light at the shrine, relative to its town, in the month the
* urs falls in. Only the Hijri drift identifies it (a fixed solar date is absorbed by the zone x calendar-month FE).
* SEs clustered by shrine; wild cluster bootstrap; randomization inference over schedule rotations.
*
* Where both sources date the same shrine they disagree on the month for 8 places (auqaf_vs_archive_dates.csv), a
* question Rauf ruled on 1 November 2026: the Auqaf calendar governs. Every combination is still estimated:
*   V1 archive dates only (18 Hijri)        V2 Auqaf dates only (48)
*   V3 union, the 8 conflicting shrines dropped
*   V4 union, the Auqaf date governing (MAIN, Rauf's ruling)       V5 union, the archive date governing
* U2 event time, U3 randomization inference and U4 subsamples are on V4.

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
capture confirm string variable dates_compare
if _rc tostring dates_compare, replace
replace dates_compare = "" if dates_compare == "."
gen byte conflict = dates_compare == "differ"
* the five variants: a schedule and a sample each
gen double u1 = urs_share_archive
gen byte s1 = archive_hijri == 1
gen double u2 = urs_share_auqaf
gen byte s2 = has_auqaf == 1
gen double u3 = cond(archive_hijri == 1, urs_share_archive, urs_share_auqaf)
gen byte s3 = (archive_hijri == 1 | has_auqaf == 1) & !conflict
gen double u4 = cond(has_auqaf == 1, urs_share_auqaf, urs_share_archive)
gen byte s4 = has_auqaf == 1 | (archive_hijri == 1 & !conflict)
gen double u5 = cond(archive_hijri == 1, urs_share_archive, urs_share_auqaf)
gen byte s5 = archive_hijri == 1 | has_auqaf == 1
local VNAME1 archive
local VNAME2 auqaf
local VNAME3 union_no_conflict
local VNAME4 union_auqaf_rules
local VNAME5 union_archive_rules
egen long pz = group(sid core)
xtset pz t

* ---- U1: every variant -----------------------------------------------------------------------------
forvalues v = 1/5 {
    gen double cu`v' = core * u`v'
    quietly reghdfe y cu`v' if s`v', absorb(sid#t sid#core#cal_month sid#core#year) vce(cluster sid)
    post_row U U1_urs y cu`v' `VNAME`v'' "core x urs share; shrine-month, zone-calmonth, zone-year FE" ///
        _b[cu`v'] _se[cu`v'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_shrine shrine_month "`=e(N_clust)' shrines"
}
* wild cluster bootstrap for the main variant (V4), V3 and the two single-source ones
foreach v in 4 3 2 1 {
    quietly reghdfe y cu`v' i.sid#i.core#i.cal_month i.sid#i.core#i.year if s`v', absorb(sid#t) vce(cluster sid)
    local bb = _b[cu`v']
    local nn = e(N)
    boottest cu`v', reps(9999) weight(webb) seed(20261101) nograph
    post_row U U1_boot y cu`v' `VNAME`v'' "same model, wild cluster bootstrap" `bb' . . `nn' . wild_webb_9999 ///
        shrine_month "boottest p=`=string(r(p),"%6.4f")'; CI [`=string(r(CI)[1,1],"%6.3f")', `=string(r(CI)[1,2],"%6.3f")']"
}

* ---- U2 event time, main variant -----------------------------------------------------------------
gen byte ua4 = u4 > 0
foreach k in 1 2 3 {
    gen byte lead`k' = F`k'.ua4
    gen byte lag`k' = L`k'.ua4
    replace lead`k' = 0 if missing(lead`k')
    replace lag`k' = 0 if missing(lag`k')
    gen double c_lead`k' = core * lead`k'
    gen double c_lag`k' = core * lag`k'
}
gen double c_urs0 = core * ua4
quietly reghdfe y c_lead3 c_lead2 c_lead1 c_urs0 c_lag1 c_lag2 c_lag3 if s4, ///
    absorb(sid#t sid#core#cal_month sid#core#year) vce(cluster sid)
foreach v in c_lead3 c_lead2 c_lead1 c_urs0 c_lag1 c_lag2 c_lag3 {
    post_row U U2_event y `v' union_auqaf_rules "core x 1[urs month + k]; same FE" _b[`v'] _se[`v'] ///
        `=e(df_r)' `=e(N)' `=e(r2)' cluster_shrine shrine_month "k from the variable name"
}

* ---- U4 subsamples, main variant (before U3 changes the data) --------------------------------------
gen byte day_prec = precision == "day"
foreach smp in day month cf auqaf_only archive_dated {
    if "`smp'" == "day" local cond "if s4 & day_prec"
    if "`smp'" == "month" local cond "if s4 & !day_prec"
    if "`smp'" == "cf" local cond "if s4 & cf_mean >= 2"
    if "`smp'" == "auqaf_only" local cond "if s4 & archive_hijri == 0"
    if "`smp'" == "archive_dated" local cond "if s4 & archive_hijri == 1"
    capture quietly reghdfe y cu4 `cond', absorb(sid#t sid#core#cal_month sid#core#year) vce(cluster sid)
    if !_rc {
        post_row U U4_het y cu4 `smp' "main variant; `smp' subsample" _b[cu4] _se[cu4] `=e(df_r)' `=e(N)' ///
            `=e(r2)' cluster_shrine shrine_month "`=e(N_clust)' shrines"
    }
}

* ---- U3 randomization inference, main variant: each shrine given another shrine's schedule ----------
keep if s4
preserve
keep if core
keep sid ym u4
egen hid = group(sid)
quietly summarize hid
local H = r(max)
drop sid
rename u4 sched
tempfile sch
save `sch'
restore
egen hid = group(sid)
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
}
local nge = 0
forvalues k = 0/`=`H'-1' {
    if abs(`bk`k'') >= abs(`bk0') - 1e-12 local ++nge
}
post_row U U3_ri y cu4 union_auqaf_rules "randomization inference over `H' schedule rotations" `bk0' . . . . RI ///
    shrine_month "RI p=`=string(`nge'/`H',"%5.3f")' (`nge' of `H' rotations as large in absolute value)"

postclose `h'
use results/U_urs.dta, clear
list test source spec b se p n note, sep(0) abbreviate(16)
export delimited using results/U_urs.csv, replace
log close
