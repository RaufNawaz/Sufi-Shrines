* F_form47.do -- 2024: did the revision from Form 47 to the final count move with shrines?
*
* Rauf, 31 October 2026: Form 47 is the result of record; the revised count is the post-change result; is the
* change related to shrines? Data: stata/data/form47_seats.csv and form47_top2.csv (build_form47_panel.py).
* Every change is in votes per 100 Form-47 valid votes, measured on the Form-47 winner and runner-up (the only
* candidates Form 47 gives votes for).
*
* F1  seat level: the revision (margin moved toward the Form-47 winner; its absolute size; any change; valid votes
*     added; reversal) on shrine density of the seat's district group, by source, province FE, controls for size,
*     urbanisation, registered voters, the Form-47 margin and turnout; SEs clustered by district group (seats in
*     one group share the exposure). All seats, and the 231 clean ones (no label conflict, no flag on the form).
* F2  seats where exactly one of the top two is PTI-backed: the revision's net move toward PTI on shrine density.
* F3  within seat (top-two stack, seat FE): did candidates with a spiritual title gain in the revision relative to
*     their rival, and more so where shrines are dense?
* Shrine exposure is district-level (no 2023 constituency boundaries in hand), so these are associations
* across districts, not seats.

version 17
clear all
set more off
do _programs.do
capture mkdir results
log using results/F_form47.log, replace text
tempname h
postfile `h' str12 design str24 test str32 outcome str32 regressor str20 source str48 spec ///
    double(b se p ci_lo ci_hi n r2) str24 setype str16 fe str120 note ///
    using results/F_form47.dta, replace
global RESULTS `h'

import delimited using data/form47_seats.csv, clear asdouble case(preserve) stringcols(1 2 3) encoding(utf-8)
encode province, gen(prov)
encode district_group, gen(grp)
gen double lpop = ln(pop_used)
gen double larea = ln(area_km2)
gen double lreg = ln(registered)
foreach s in main_muslim main main_saint auqaf osm_muslim_t geonames_muslim_t archive_muslim_t doam_muslim_t {
    gen double lx_`s' = ln(1 + n_`s')
    quietly summarize lx_`s'
    gen double z_`s' = (lx_`s' - r(mean)) / r(sd)
}
gen double pc_main_muslim = asinh(n_main_muslim / pop_used * 1e5)
quietly summarize pc_main_muslim
gen double z_pc_main_muslim = (pc_main_muslim - r(mean)) / r(sd)
local CTRL lpop larea urban_share lreg margin_f47 turnout_f47 seats_in_group
summarize d_w d_r d_margin abs_d_margin changed d_valid reversal d_pti z_* `CTRL'

* ---- F1: the revision on shrine density, source by source -----------------------------------------
foreach y in d_margin abs_d_margin changed d_valid reversal {
    foreach s in main_muslim pc_main_muslim main main_saint auqaf osm_muslim_t geonames_muslim_t archive_muslim_t doam_muslim_t {
        foreach smp in all clean {
            local cond ""
            if "`smp'" == "clean" local cond "if clean == 1"
            quietly reghdfe `y' z_`s' `CTRL' `cond', absorb(prov) vce(cluster grp)
            post_row F F1_revision `y' z_`s' `s' "`smp' seats; province FE + controls" _b[z_`s'] _se[z_`s'] ///
                `=e(df_r)' `=e(N)' `=e(r2)' cluster_group province "per SD of log(1+shrines); y per 100 F47 valid votes"
        }
    }
}
* wild cluster bootstrap for the main measure (few clusters in some provinces)
foreach y in d_margin abs_d_margin d_valid {
    quietly regress `y' z_main_muslim `CTRL' i.prov, vce(cluster grp)
    local bb = _b[z_main_muslim]
    local nn = e(N)
    boottest z_main_muslim, reps(9999) weight(webb) seed(20261031) nograph
    post_row F F1_boot `y' z_main_muslim main_muslim "all seats; province dummies + controls" ///
        `bb' . . `nn' . wild_webb_9999 province "boottest p=`=string(r(p),"%6.4f")'"
}

* ---- F2: the net move toward PTI-backed candidates ---------------------------------------------
foreach s in main_muslim main auqaf osm_muslim_t geonames_muslim_t {
    foreach smp in all clean {
        local cond "if pti_contest == 1"
        if "`smp'" == "clean" local cond "if pti_contest == 1 & clean == 1"
        quietly reghdfe d_pti z_`s' `CTRL' `cond', absorb(prov) vce(cluster grp)
        post_row F F2_toward_pti d_pti z_`s' `s' "`smp' PTI-vs-other seats; province FE + controls" ///
            _b[z_`s'] _se[z_`s'] `=e(df_r)' `=e(N)' `=e(r2)' cluster_group province "+ = revision moved toward PTI"
    }
}
quietly summarize d_pti if pti_contest == 1
post_row F F2_mean d_pti constant all "mean net move toward PTI, PTI-vs-other seats" `=r(mean)' ///
    `=r(sd)/sqrt(r(N))' . `=r(N)' . mean_se none "per 100 F47 valid votes"
quietly summarize d_pti if pti_contest == 1 & clean == 1
post_row F F2_mean d_pti constant clean "mean, clean seats" `=r(mean)' `=r(sd)/sqrt(r(N))' . `=r(N)' . mean_se none ""

* ---- F4: TLP, the Barelvi party, and shrines (adaad.org, "Punching above its vote", 14 Oct 2026) ----------
* adaad's published seat file (data/2026-10/tlp_margin_seats_2024.csv, CC BY 4.0; built from aiwan's 2024
* candidate results): TLP's vote share per seat, and whether TLP polled more than the winning margin while
* finishing third or lower ("above_margin"). Does either follow shrine density? Revised-count margins, as adaad's.
preserve
import delimited using data/adaad_tlp_margin_seats_2024.csv, clear asdouble case(preserve) stringcols(1 2 3) ///
    encoding(utf-8)
rename na seat
gen byte tlp_above = above_margin == "True"
tempfile tlp
save `tlp'
restore
preserve
merge 1:1 seat using `tlp', keep(match) nogen
foreach s in main_muslim main_saint auqaf osm_muslim_t geonames_muslim_t {
    foreach y in tlp_pct tlp_above {
        quietly reghdfe `y' z_`s' lpop larea urban_share lreg, absorb(prov) vce(cluster grp)
        post_row F F4_tlp `y' z_`s' `s' "all seats; province FE + size, urban, registered" _b[z_`s'] _se[z_`s'] ///
            `=e(df_r)' `=e(N)' `=e(r2)' cluster_group province "adaad TLP seat file; per SD of log shrines"
    }
}
foreach y in tlp_pct tlp_above {
    quietly reghdfe `y' z_main_muslim lpop larea urban_share lreg if province == "PK6", noabsorb vce(cluster grp)
    post_row F F4_tlp `y' z_main_muslim main_muslim "Punjab seats; size, urban, registered" _b[z_main_muslim] ///
        _se[z_main_muslim] `=e(df_r)' `=e(N)' `=e(r2)' cluster_group none "84% of TLP's vote is in Punjab"
}
restore

* ---- F3: within seat, titled candidates ---------------------------------------------------------
tempfile zt
preserve
keep seat z_main_muslim z_auqaf clean
save `zt'
restore
preserve
import delimited using data/form47_top2.csv, clear asdouble case(preserve) stringcols(1 2) encoding(utf-8)
encode seat, gen(sid)
encode district_group, gen(grp)
merge m:1 seat using `zt', nogen keep(match) keepusing(z_main_muslim z_auqaf clean)
gen double title_x_shrine = title * z_main_muslim
gen double title_x_auqaf = title * z_auqaf
foreach smp in all clean {
    local cond ""
    if "`smp'" == "clean" local cond "if clean == 1"
    quietly reghdfe d_votes title pti f47_winner `cond', absorb(sid) vce(cluster grp)
    post_row F F3_title d_votes title title "`smp'; top-two stack, seat FE; pti, F47 winner" _b[title] _se[title] ///
        `=e(df_r)' `=e(N)' `=e(r2)' cluster_group seat "titled candidate's gain relative to rival"
    post_row F F3_pti d_votes pti pti "`smp'; top-two stack, seat FE; title, F47 winner" _b[pti] _se[pti] ///
        `=e(df_r)' `=e(N)' `=e(r2)' cluster_group seat "PTI-backed candidate's gain relative to rival"
    quietly reghdfe d_votes title title_x_shrine title_x_auqaf pti f47_winner `cond', absorb(sid) vce(cluster grp)
    post_row F F3_title_shrine d_votes title_x_shrine main_muslim "`smp'; + title x shrine density, title x Auqaf" ///
        _b[title_x_shrine] _se[title_x_shrine] `=e(df_r)' `=e(N)' `=e(r2)' cluster_group seat ""
    post_row F F3_title_auqaf d_votes title_x_auqaf auqaf "`smp'; + title x shrine density, title x Auqaf" ///
        _b[title_x_auqaf] _se[title_x_auqaf] `=e(df_r)' `=e(N)' `=e(r2)' cluster_group seat ""
}
count if title == 1
restore

postclose `h'
use results/F_form47.dta, clear
* Benjamini-Hochberg q over the F1 and F2 family
gen double pv = p
gen byte fam = inlist(test, "F1_revision", "F2_toward_pti")
sort fam pv
by fam: gen double rank = _n if fam == 1
by fam: egen double m = count(pv) if fam == 1
gen double q = pv * m / rank if fam == 1
gsort fam -pv
by fam: replace q = min(q, q[_n - 1]) if fam == 1 & _n > 1
replace q = min(q, 1) if !missing(q)
drop rank m fam
sort test outcome regressor spec
list test outcome source spec b se pv q n if inlist(test, "F1_revision", "F2_toward_pti") & pv < .1, sep(0) abbreviate(16)
list test outcome source spec b se pv n if !inlist(test, "F1_revision", "F2_toward_pti"), sep(0) abbreviate(16)
save results/F_form47.dta, replace
export delimited using results/F_form47.csv, replace
log close
