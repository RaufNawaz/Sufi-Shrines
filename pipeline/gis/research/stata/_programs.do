* _programs.do -- shared programs for the shrines x welfare designs (31 Oct 2026)
* Only built-in Stata plus reghdfe/ftools (installed). No SSC packages beyond those.
*
*   conley_fe   y x1 [x2..], fe(var) xc(var) yc(var) cutoff(km) [cluster(var)]
*               OLS with fixed effects absorbed by demeaning (reghdfe), then Conley (1999) standard
*               errors with a Bartlett kernel on projected coordinates in metres. Returns r(b), r(V)
*               for the named regressors and r(N). Coefficients equal reghdfe's exactly (FWL).
*   oster_delta Oster (2019) delta for beta = 0: first-order approximation, and the exact root (psacalc)
*               delta ~= b_long*(R_long - R_short) / ((b_short - b_long)*(Rmax - R_long)),
*               with Rmax = min(1, 1.3*R_long); and beta* at delta = 1. Not the exact cubic of psacalc.
*   post_row    appends one estimate to the results file opened by the master do-file.

capture program drop conley_fe
program define conley_fe, rclass
    syntax varlist(min=2 numeric) [if] [in], fe(varname) xc(varname) yc(varname) CUToff(real)
    marksample touse
    markout `touse' `fe' `xc' `yc'
    gettoken y xs : varlist
    tempvar r
    local dm ""
    foreach v of local varlist {
        tempvar d_`v'
        quietly reghdfe `v' if `touse', absorb(`fe') resid(`d_`v'')
        local dm `dm' `d_`v''
    }
    markout `touse' `dm'
    gettoken dy dx : dm
    quietly regress `dy' `dx' if `touse', noconstant
    tempname b
    matrix `b' = e(b)
    quietly predict double `r' if `touse', resid
    mata: _conley_v("`dx'", "`r'", "`xc'", "`yc'", "`touse'", `cutoff'*1000)
    tempname V
    matrix `V' = r(V)
    matrix colnames `b' = `xs'
    matrix colnames `V' = `xs'
    matrix rownames `V' = `xs'
    return matrix b = `b'
    return matrix V = `V'
    return scalar N = r(N)
end

mata:
void _conley_v(string scalar xv, string scalar ev, string scalar xcv, string scalar ycv,
               string scalar tv, real scalar cut)
{
    real matrix X, U, M, XtXi
    real colvector e, cx, cy, p, d, w, idx
    real scalar n, k, i, lo, hi
    X  = st_data(., tokens(xv), tv)
    e  = st_data(., ev, tv)
    cx = st_data(., xcv, tv)
    cy = st_data(., ycv, tv)
    n = rows(X); k = cols(X)
    p = order(cx, 1)
    X = X[p, .]; e = e[p]; cx = cx[p]; cy = cy[p]
    U = X :* e
    M = J(k, k, 0)
    lo = 1; hi = 1
    for (i = 1; i <= n; i++) {
        while (cx[i] - cx[lo] > cut) lo++
        // Mata does not short-circuit &&, so the bound is checked before the subscript
        while (hi < n) {
            if (cx[hi + 1] - cx[i] > cut) break
            hi++
        }
        idx = (lo::hi)
        d = sqrt((cx[idx] :- cx[i]):^2 + (cy[idx] :- cy[i]):^2)
        w = (d :< cut) :* (1 :- d / cut)
        M = M + U[i, .]' * (w' * U[idx, .])
    }
    M = (M + M') / 2
    XtXi = invsym(X' * X)
    st_matrix("r(V)", XtXi * M * XtXi)
    st_numscalar("r(N)", n)
}
end

capture program drop oster_delta
program define oster_delta, rclass
    * oster_delta y treat, short(controls in short) long(controls in long) absorb(fe)
    syntax varlist(min=2 max=2), [short(varlist) long(varlist) absorb(varname)]
    gettoken y t : varlist
    if "`absorb'" != "" {
        quietly reghdfe `y' `t' `short', absorb(`absorb')
        local bs = _b[`t']
        local rs = e(r2)
        quietly reghdfe `y' `t' `long', absorb(`absorb')
    }
    else {
        quietly regress `y' `t' `short'
        local bs = _b[`t']
        local rs = e(r2)
        quietly regress `y' `t' `long'
    }
    local bl = _b[`t']
    local rl = e(r2)
    local rmax = min(1, 1.3 * `rl')
    local delta = .
    if (`bs' - `bl') != 0 & (`rmax' - `rl') > 0 {
        local delta = `bl' * (`rl' - `rs') / ((`bs' - `bl') * (`rmax' - `rl'))
    }
    local bstar = .
    if (`rl' - `rs') > 0 local bstar = `bl' - (`bs' - `bl') * (`rmax' - `rl') / (`rl' - `rs')
    * Exact root with psacalc (Oster 2019), fixed effects entered as dummies in BOTH regressions, so they
    * count as observed controls exactly as in the approximation above. Added 31 October 2026, when the
    * SSC packages were allowed: for B1 the approximation gave 68 and the exact root 12.5 (V_packages.do),
    * partly because the two reghdfe calls above need not share a sample. Use delta_exact.
    local dexact = .
    local bexact = .
    capture which psacalc
    if !_rc {
        capture drop _osfe_*
        local fed ""
        if "`absorb'" != "" {
            quietly tabulate `absorb', gen(_osfe_)
            local k = r(r)
            if `k' > 1 local fed _osfe_2-_osfe_`k'
        }
        quietly regress `y' `t' `long' `fed'
        capture quietly psacalc delta `t', mcontrol(`short' `fed') rmax(`rmax')
        if !_rc local dexact = r(delta)
        capture quietly psacalc beta `t', mcontrol(`short' `fed') rmax(`rmax') delta(1)
        if !_rc local bexact = r(beta)
        capture drop _osfe_*
    }
    return scalar delta = `delta'
    return scalar bstar = `bstar'
    return scalar delta_exact = `dexact'
    return scalar bstar_exact = `bexact'
    return scalar b_short = `bs'
    return scalar b_long = `bl'
    return scalar r_short = `rs'
    return scalar r_long = `rl'
    return scalar rmax = `rmax'
end

capture program drop post_row
program define post_row
    * post_row design test outcome regressor source spec b se df n r2 setype fe note
    args design test outcome regressor source spec b se df n r2 setype fe note
    local p = .
    if `se' > 0 & `se' < . {
        if `df' < . & `df' > 0 local p = 2 * ttail(`df', abs(`b' / `se'))
        else local p = 2 * normal(-abs(`b' / `se'))
    }
    local crit = cond(`df' < . & `df' > 0, invttail(`df', 0.025), invnormal(0.975))
    post $RESULTS ("`design'") ("`test'") ("`outcome'") ("`regressor'") ("`source'") ("`spec'") ///
        (`b') (`se') (`p') (`b' - `crit' * `se') (`b' + `crit' * `se') (`n') (`r2') ("`setype'") ///
        ("`fe'") ("`note'")
end
