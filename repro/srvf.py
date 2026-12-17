"""Spatially resolved view-factor (SRVF) model for bifacial rear irradiance.

Stage 3 expert test, 2026-12-10. Design: preregistration A1–A13 (A3/A8/A9/A12/A13 APPROVED).
Geometry: x positive north, z up, y east. One row of south-facing modules,
tilt theta from horizontal, lower edge at (x=0, z=h), upper edge at
(x=+L*cos(theta), z=h+L*sin(theta)). Ground plane z=0, Lambertian albedo.
(A10/A12, 2026-12-10: the rectangle was registered mirrored in A1 — upper
edge at x=-L*cos(theta) — and corrected here; the mirror overestimated June
rear irradiance by +5.34%. See preregistration-amendment-A10.md/A12.md.)

Per hour:
 1. Solar position (pvlib SPA).
 2. Front POA: Perez transposition (pvlib).
 3. Ground illumination: ground cells sunlit/shaded by analytic projection of
    the module rectangles onto z=0. Sunlit cells receive DNI*cos(zen) +
    DHI*F_sky(cell); shaded cells receive DHI*F_sky(cell) only, where
    F_sky(cell) is the irradiance-weighted sky-view factor of the horizontal
    cell, 1 - (1/pi)*int_blocked cos(theta) dOmega (amended 2026-12-11 from
    the unweighted 1 - solid_angle(modules)/(2*pi) of A2 C2; see _build_fsky).
 4. Rear irradiance: 3D view-factor integral over ground cells
    dF = cos(beta_rear)*cos(beta_ground)/(pi*r^2)*dA of rho*G_ground,
    plus rear sky diffuse DHI*F_sky,rear, plus rear beam DNI*max(0, cos AOI_rear).
 5. Faiman temperature model; DC power with measured temperature coefficients;
    AC with 0.97 inverter efficiency and 290 W clipping (Enphase IQ6+).
"""
import numpy as np
import pandas as pd
import pvlib

# --- A9 J1 (2026-12-10): production ground grid = stretched grid --------------
# D0 diagnosed the production grid (+/-12 m x / +/-38 m y, 0.25 m cells) as
# pure far-ground truncation: W row-sum deficit -0.69% (10 deg), -2.53%
# (30 deg), -5.26%/-6.72%/-8.29% (60 deg, h = 0.40/0.70/1.00 m), vs
# -0.00%..-0.06% on this stretched grid. A1's "beyond +/-12 m weight <2%"
# claim is withdrawn as false at 60 deg. The stretched grid replaces the
# production grid for ALL benchmark and validation runs from A9 on (explicit
# integration to +/-3200 m; NO post-hoc rescaling of the ground component).
# The SRVFGeometry default grid is deliberately NOT changed: the A3 D1
# convergence unit test refines the default 0.25 m grid to 0.125 m, which
# only makes sense on the uniform grid. Callers pass
# grid_bands=STRETCHED_GRID_BANDS explicitly; that is the J1 change.
STRETCHED_GRID_BANDS = [(12, 0.25), (50, 1.0), (200, 4.0), (800, 16.0),
                        (3200, 64.0)]


def stretched_bands(half_m):
    """Stretched-grid bands out to +/-half_m (m), for domain sensitivity.

    Band edges/cells double outward (0.25 m near the row, then 1/4/16/32/64/
    128 m), so the cell count per axis stays ~400 whatever the half-extent.
    half_m must be one of 1600 / 3200 / 6400 (registered sensitivity set).
    """
    table = {
        1600: [(12, 0.25), (50, 1.0), (200, 4.0), (800, 16.0), (1600, 32.0)],
        3200: list(STRETCHED_GRID_BANDS),
        6400: [(12, 0.25), (50, 1.0), (200, 4.0), (800, 16.0),
               (3200, 64.0), (6400, 128.0)],
    }
    if half_m not in table:
        raise ValueError(f"stretched_bands: half_m must be 1600/3200/6400, got {half_m}")
    return list(table[half_m])


def _subtriangle_centroids(a, b, c, n=4):
    """Centroids and areas of the n^2 subtriangles of triangle (a, b, c)."""
    P = {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            P[(i, j)] = a + (i / n) * (b - a) + (j / n) * (c - a)
    tris = []
    for i in range(n):
        for j in range(n - i):
            tris.append((P[(i, j)], P[(i + 1, j)], P[(i, j + 1)]))
            if i + j < n - 1:
                tris.append((P[(i + 1, j)], P[(i + 1, j + 1)], P[(i, j + 1)]))
    big_area = 0.5 * np.linalg.norm(np.cross(b - a, c - a))
    cents = np.array([(p + q + r) / 3.0 for (p, q, r) in tris])
    return cents, np.full(len(tris), big_area / len(tris))


def _cos_weighted_blocked(obs, a, b, c, n=4):
    """(1/pi) * integral over triangle of cos(theta) dOmega, per observer.

    theta is the zenith angle of the ray from the observer to the triangle
    point; dOmega = |n.(o-p)|/r^2 dA. Centroid rule on n^2 subtriangles.
    Convergence (2026-12-11, h=0.70 m, tilt 60 deg, W-weighted constants):
    n=2/4/8 give c_fsky_rear 0.65156/0.65171/0.65176 and c_fsky_front
    0.24457/0.24454/0.24454, so n=4 is converged to <0.001.
    """
    nrm = np.cross(b - a, c - a)
    nhat = nrm / np.linalg.norm(nrm)
    cents, areas = _subtriangle_centroids(a, b, c, n)
    tot = np.zeros(obs.shape[0])
    for g, dA in zip(cents, areas):
        rv = g[None, :] - obs
        r = np.linalg.norm(rv, axis=1)
        cos_th = rv[:, 2] / r
        cos_g = np.abs((obs - g[None, :]) @ nhat) / r
        tot += cos_th * cos_g * dA / r ** 2
    return tot / np.pi


def solid_angle_triangle(o, a, b, c):
    """Solid angle (sr) subtended by triangle ABC as seen from points O.

    o: (N,3) array of observation points; a,b,c: (3,) triangle vertices.
    van Oosterom & Strackee formula. Returns (N,) array.
    """
    va = a[None, :] - o
    vb = b[None, :] - o
    vc = c[None, :] - o
    na = np.linalg.norm(va, axis=1)
    nb = np.linalg.norm(vb, axis=1)
    nc = np.linalg.norm(vc, axis=1)
    num = np.abs(np.einsum('ij,ij->i', va, np.cross(vb, vc)))
    den = (na * nb * nc
           + na * np.einsum('ij,ij->i', vb, vc)
           + nb * np.einsum('ij,ij->i', vc, va)
           + nc * np.einsum('ij,ij->i', va, vb))
    return 2.0 * np.arctan2(num, den)


def _point_in_parallelogram(px, py, A, B, D):
    """Vectorized point-in-parallelogram test (2D, x-y plane).

    Parallelogram corners A, B, D (C = B + D - A). P = A + u*(B-A) + v*(D-A).
    Returns boolean array, True inside (including boundary).
    """
    ABx, ABy = B[0] - A[0], B[1] - A[1]
    ADx, ADy = D[0] - A[0], D[1] - A[1]
    det = ABx * ADy - ABy * ADx
    rx = px - A[0]
    ry = py - A[1]
    u = (rx * ADy - ry * ADx) / det
    v = (ABx * ry - ABy * rx) / det
    return (u >= -1e-12) & (u <= 1 + 1e-12) & (v >= -1e-12) & (v <= 1 + 1e-12)


class SRVFGeometry:
    """Fixed geometry: module row, ground grid, sky-view factors, view-factor matrix.

    Parameters
    ----------
    h : float, lower-edge mounting height (m).
    tilt_deg : float, module tilt from horizontal (deg).
    L, W : float, module slope length and width (m).
    n_modules : int, modules in the row (4 for the 3D validation row).
    gap : float, gap between adjacent modules (m). Ignored in 2D mode.
    ground_half : float, ground grid half-extent in x and y (m).
    ground_y_half : float or None, ground half-extent in y (m); defaults to ground_half.
    cell : float, ground cell size (m).
    n_slope : int, slope points per module (8 registered; 16 for convergence test).
    mode_2d : bool, infinite-row mode: one long continuous rectangle (no gaps),
        strip shadow; ground illumination y-invariant.
    row_half : float, half-length of the long row in 2D mode (m).
    """

    def __init__(self, h, tilt_deg, L=1.65, W=0.99, n_modules=4, gap=0.25,
                 ground_half=12.0, ground_y_half=None, cell=0.25, n_slope=8,
                 mode_2d=False, row_half=38.0, grid_bands=None):
        self.h = float(h)
        self.tilt = np.radians(tilt_deg)
        self.tilt_deg = float(tilt_deg)
        self.L = float(L)
        self.W = float(W)
        self.n_modules = int(n_modules)
        self.gap = float(gap)
        self.cell = float(cell)
        self.n_slope = int(n_slope)
        self.mode_2d = mode_2d
        self.ground_half = float(ground_half)
        self.ground_y_half = float(ground_y_half) if ground_y_half is not None else float(ground_half)
        self.row_half = float(row_half)
        self.grid_bands = grid_bands

        th = self.tilt
        self.cos_t = np.cos(th)
        self.sin_t = np.sin(th)
        # Rear normal (north, below horizontal): (sin(theta), 0, -cos(theta))
        self.n_rear = np.array([self.sin_t, 0.0, -self.cos_t])
        # Unobstructed view factors
        self.F_sky_rear = (1.0 - self.cos_t) / 2.0
        self.F_ground_rear = (1.0 + self.cos_t) / 2.0

        # --- module rectangles: list of 4-corner arrays, each (4,3) in (x,y,z) ---
        self.rects = []
        if mode_2d:
            # One long continuous rectangle, y in [-row_half, row_half]
            self.rects.append(self._rect_corners(-row_half, row_half))
        else:
            total_w = n_modules * W + (n_modules - 1) * gap
            y0 = -total_w / 2.0
            for m in range(n_modules):
                ya = y0 + m * (W + gap)
                yb = ya + W
                self.rects.append(self._rect_corners(ya, yb))
        # Central module(s) for slope points: the two middle modules (3D) or the
        # long rectangle (2D). Slope points run from lower to upper edge.
        self.slope_points = self._slope_points()
        # --- ground grid ---
        # Uniform grid by default; grid_bands=[(outer_edge, cell_size), ...]
        # gives a stretched grid (fine near the row, coarse far away), used
        # only for the h->infinity limit test.
        self.gx, self.gy, self.dA = self._ground_grid()
        self.nc = self.gx.size
        self._build_fsky()
        self._build_W()
        # A4 E5: front view-factor matrix (same machinery as the rear W).
        # Front normal (south-up): (-sin(theta), 0, cos(theta)).
        self.n_front = np.array([-self.sin_t, 0.0, self.cos_t])
        self.F_sky_front = (1.0 + self.cos_t) / 2.0
        self.F_ground_front = (1.0 - self.cos_t) / 2.0
        self._build_W_front()

    def _grid_1d(self, half, cell):
        if self.grid_bands is None:
            xs = np.arange(-half + cell / 2, half, cell)
            return xs, np.full(xs.size, cell)
        edges = [0.0]
        start = 0.0
        for outer, cs in self.grid_bands:
            n = int(np.ceil((outer - start) / cs))
            edges.extend(list(start + cs * np.arange(1, n + 1)))
            edges[-1] = outer
            start = outer
        edges = np.array(sorted(set(edges)))
        pos = (edges[:-1] + edges[1:]) / 2.0
        widths = np.diff(edges)
        xs = np.concatenate([-pos[::-1], pos])
        ws = np.concatenate([widths[::-1], widths])
        return xs, ws

    def _ground_grid(self):
        xs, dx = self._grid_1d(self.ground_half, self.cell)
        ys, dy = self._grid_1d(self.ground_y_half, self.cell)
        gx, gy = np.meshgrid(xs, ys)
        dA = np.outer(dy, dx).ravel()
        return gx.ravel(), gy.ravel(), dA

    def _rect_corners(self, ya, yb):
        h, ct, st, L = self.h, self.cos_t, self.sin_t, self.L
        # lower edge (x=0, z=h), upper edge (x=+L*cos, z=h+L*sin) [A10/A12]
        return np.array([
            [0.0, ya, h],
            [0.0, yb, h],
            [L * ct, yb, h + L * st],
            [L * ct, ya, h + L * st],
        ])

    def _slope_points(self):
        # Points along the slope of the central module(s), at fractions
        # (i+0.5)/n_slope of L from the lower edge. 3D: two central modules.
        fracs = (np.arange(self.n_slope) + 0.5) / self.n_slope
        pts = []
        if self.mode_2d:
            ycs = [0.0]
        else:
            total_w = self.n_modules * self.W + (self.n_modules - 1) * self.gap
            y0 = -total_w / 2.0
            mid = self.n_modules // 2
            ycs = []
            for m in (mid - 1, mid):
                ya = y0 + m * (self.W + self.gap)
                ycs.append(ya + self.W / 2.0)
        for yc in ycs:
            for f in fracs:
                pts.append(np.array([f * self.L * self.cos_t, yc,
                                     self.h + f * self.L * self.sin_t]))
        return np.array(pts)

    def _build_fsky(self):
        # F_sky,ground(cell): irradiance-weighted sky-view factor for the
        # horizontal ground cell, F_sky = 1 - (1/pi) * int_blocked cos(theta)
        # dOmega. Diffuse irradiance on a horizontal surface is proportional
        # to the cosine-weighted solid angle, not the unweighted fraction:
        # the earlier 1 - Omega_modules/(2*pi) (A2 C2) understates obstruction
        # by overhead modules and overstates it near the horizon. Amended
        # 2026-12-11 (Gemini final review, seg2 BLOCKING #6): the unweighted
        # value is kept as f_sky_unweighted for the record; f_sky is now the
        # cosine-weighted factor. Effect at h=0.70 m, tilt 60 deg: W-weighted
        # c_fsky_rear 0.6752 -> 0.6517 (-3.48%), c_fsky_front 0.2435 -> 0.2445
        # (+0.42%); verified against an independent Monte Carlo ray check.
        obs = np.stack([self.gx, self.gy, np.zeros(self.nc)], axis=1)
        omega = np.zeros(self.nc)
        for rect in self.rects:
            for tri in ((0, 1, 2), (0, 2, 3)):
                omega += solid_angle_triangle(obs, rect[tri[0]], rect[tri[1]], rect[tri[2]])
        self.f_sky_unweighted = np.clip(1.0 - omega / (2.0 * np.pi), 0.0, 1.0)
        blocked = np.zeros(self.nc)
        for rect in self.rects:
            for tri in ((0, 1, 2), (0, 2, 3)):
                blocked += _cos_weighted_blocked(obs, rect[tri[0]], rect[tri[1]], rect[tri[2]])
        self.f_sky = np.clip(1.0 - blocked, 0.0, 1.0)

    def _build_W(self):
        # W[p, j] = cos(beta_rear)*cos(beta_ground)/(pi*r^2)*dA for slope point p
        # and ground cell j. Computed in chunks to bound memory.
        P = self.slope_points  # (P,3)
        C = np.stack([self.gx, self.gy, np.zeros(self.nc)], axis=1)  # (N,3)
        W = np.zeros((P.shape[0], self.nc))
        chunk = 2048
        for s in range(0, self.nc, chunk):
            Ce = C[s:s + chunk]
            rv = Ce[None, :, :] - P[:, None, :]  # (P, chunk, 3)
            r = np.linalg.norm(rv, axis=2)
            cos_rear = np.einsum('pij,j->pi', rv, self.n_rear) / r
            cos_ground = P[:, 2:3] / r  # (P_z - 0)/r
            W[:, s:s + chunk] = (np.clip(cos_rear, 0.0, None) * cos_ground
                                 / (np.pi * r ** 2) * self.dA[s:s + chunk])
        self.W = W

    def _build_W_front(self):
        # W_front[p, j]: same kernel as W but with the front normal.
        # (A4 E5; added 2026-12-10, computation phase.)
        P = self.slope_points
        C = np.stack([self.gx, self.gy, np.zeros(self.nc)], axis=1)
        Wf = np.zeros((P.shape[0], self.nc))
        chunk = 2048
        for s in range(0, self.nc, chunk):
            Ce = C[s:s + chunk]
            rv = Ce[None, :, :] - P[:, None, :]  # (P, chunk, 3)
            r = np.linalg.norm(rv, axis=2)
            cos_front = np.einsum('pij,j->pi', rv, self.n_front) / r
            cos_ground = P[:, 2:3] / r
            Wf[:, s:s + chunk] = (np.clip(cos_front, 0.0, None) * cos_ground
                                  / (np.pi * r ** 2) * self.dA[s:s + chunk])
        self.W_front = Wf

    def ground_segments(self):
        """View-factor weight of the ground per bifacialvf 1-degree segment.

        Returns (W_seg, W_seg_3d), each (P, 180-beta_deg): W_seg[p, k] is the
        sum of W[p, :] over ground cells whose direction from slope point p
        falls in segment j = beta + k, where the segment angle psi is the
        angle of the cell direction measured from north-horizontal rotating
        downward through straight-down to south (psi = atan2(z_p, dx) in the
        x-z cross-section plane; dx<0 (south) gives psi in (90, 180)).
        This is the angle bifacialvf's ground loop uses: ElvDown =
        (j - iStartGrd) degrees with iStartGrd = beta for a single row
        (A6 G1). W_seg_3d uses the 3D direction (horizontal distance
        sqrt(dx^2+dy^2), south side psi = 180 - depression) as a sensitivity.
        Sum over k of either variant equals the W row sum (partition check).
        """
        P = self.slope_points
        beta = int(round(self.tilt_deg))
        nseg = 180 - beta
        W_seg = np.zeros((P.shape[0], nseg))
        W_seg_3d = np.zeros((P.shape[0], nseg))
        for p in range(P.shape[0]):
            dx = self.gx - P[p, 0]
            dy = self.gy - P[p, 1]
            z = P[p, 2]
            psi = np.degrees(np.arctan2(z, dx))
            psi = np.where(psi < 0, psi + 180.0, psi)
            k = np.clip(psi.astype(int), 0, nseg - 1)
            np.add.at(W_seg[p], k, self.W[p])
            hd = np.sqrt(dx ** 2 + dy ** 2)
            dep3 = np.degrees(np.arctan2(z, hd))
            psi3 = np.where(dx >= 0, dep3, 180.0 - dep3)
            k3 = np.clip(psi3.astype(int), 0, nseg - 1)
            np.add.at(W_seg_3d[p], k3, self.W[p])
        return W_seg, W_seg_3d

    def shadow_mask(self, tan_z_cos_az, tan_z_sin_az):
        """Boolean (nc,) array: True where the ground cell is shaded.

        Shadow of a module corner P: (P_x - P_z*tan_z*cos_az,
        P_y - P_z*tan_z*sin_az). In 2D mode the shadow is a strip in x.
        """
        if self.mode_2d:
            # Project the two edges of the cross-section profile.
            xa = -self.h * tan_z_cos_az
            xb = self.L * self.cos_t - (self.h + self.L * self.sin_t) * tan_z_cos_az
            lo, hi = min(xa, xb), max(xa, xb)
            return (self.gx >= lo) & (self.gx <= hi)
        shaded = np.zeros(self.nc, dtype=bool)
        for rect in self.rects:
            # Project the 4 corners to z=0.
            px = rect[:, 0] - rect[:, 2] * tan_z_cos_az
            py = rect[:, 1] - rect[:, 2] * tan_z_sin_az
            # Parallelogram corners A, B, D (A=corner0, B=corner1, D=corner3)
            inside = _point_in_parallelogram(self.gx, self.gy,
                                             (px[0], py[0]), (px[1], py[1]), (px[3], py[3]))
            shaded |= inside
        return shaded

    def rear_parts(self, ghi, dhi, dni, zen, azm):
        """Module-averaged rear irradiance split into two parts (W/m2):
        ground_unit (rho=1 ground-reflected part) and sky_beam (rear sky
        diffuse + rear beam, albedo-independent). Full rear irradiance is
        albedo*ground_unit + sky_beam. Vectorized in chunks over hours."""
        T = ghi.shape[0]
        gu = np.zeros(T)
        sb = np.zeros(T)
        c_fsky = self.W @ self.f_sky  # (P,)
        day = (ghi > 0) & (np.cos(zen) > 0)
        idx = np.where(day)[0]
        chunk = 500
        for s in range(0, idx.size, chunk):
            ii = idx[s:s + chunk]
            tanc = np.tan(zen[ii]) * np.cos(azm[ii])
            tans = np.tan(zen[ii]) * np.sin(azm[ii])
            sunlit = np.zeros((ii.size, self.nc), dtype=bool)
            for k, j in enumerate(ii):
                sunlit[k] = ~self.shadow_mask(tanc[k], tans[k])
            c_sun = self.W @ sunlit.T.astype(float)
            gu_pts = (dhi[ii][None, :] * c_fsky[:, None]
                      + (dni[ii] * np.cos(zen[ii]))[None, :] * c_sun)
            cos_aoi_rear = (np.sin(zen[ii]) * np.cos(azm[ii]) * self.n_rear[0]
                            + np.cos(zen[ii]) * self.n_rear[2])
            rb = dni[ii] * np.clip(cos_aoi_rear, 0.0, None)
            sb_pts = dhi[ii][None, :] * self.F_sky_rear + rb[None, :]
            gu[ii] = gu_pts.mean(axis=0)
            sb[ii] = sb_pts.mean(axis=0)
        return np.clip(gu, 0.0, None), np.clip(sb, 0.0, None)

    def rear_and_front_parts(self, ghi, dhi, dni, zen, azm):
        """Like rear_parts but also returns the front ground unit (rho=1).

        Returns (gu, sb, fg): gu/sb as in rear_parts; fg is the
        module-averaged front ground-reflected irradiance for albedo=1,
        i.e. W_front @ G_ground where G_ground is SRVF's own (shaded,
        sky-obstructed) ground field (A4 E5). Full front ground POA is
        albedo * fg. Vectorized in chunks over hours."""
        T = ghi.shape[0]
        gu = np.zeros(T)
        sb = np.zeros(T)
        fg = np.zeros(T)
        c_fsky = self.W @ self.f_sky  # (P,)
        c_fsky_front = self.W_front @ self.f_sky  # (P,)
        day = (ghi > 0) & (np.cos(zen) > 0)
        idx = np.where(day)[0]
        chunk = 500
        for s in range(0, idx.size, chunk):
            ii = idx[s:s + chunk]
            tanc = np.tan(zen[ii]) * np.cos(azm[ii])
            tans = np.tan(zen[ii]) * np.sin(azm[ii])
            sunlit = np.zeros((ii.size, self.nc), dtype=bool)
            for k, j in enumerate(ii):
                sunlit[k] = ~self.shadow_mask(tanc[k], tans[k])
            c_sun = self.W @ sunlit.T.astype(float)
            c_sun_front = self.W_front @ sunlit.T.astype(float)
            beam_h = (dni[ii] * np.cos(zen[ii]))[None, :]
            gu_pts = (dhi[ii][None, :] * c_fsky[:, None] + beam_h * c_sun)
            fg_pts = (dhi[ii][None, :] * c_fsky_front[:, None]
                      + beam_h * c_sun_front)
            cos_aoi_rear = (np.sin(zen[ii]) * np.cos(azm[ii]) * self.n_rear[0]
                            + np.cos(zen[ii]) * self.n_rear[2])
            rb = dni[ii] * np.clip(cos_aoi_rear, 0.0, None)
            sb_pts = dhi[ii][None, :] * self.F_sky_rear + rb[None, :]
            gu[ii] = gu_pts.mean(axis=0)
            sb[ii] = sb_pts.mean(axis=0)
            fg[ii] = fg_pts.mean(axis=0)
        return (np.clip(gu, 0.0, None), np.clip(sb, 0.0, None),
                np.clip(fg, 0.0, None))

    def rear_irradiance(self, ghi, dhi, dni, zen, azm, albedo):
        """Module-averaged rear irradiance (W/m2) for arrays of hourly inputs.

        ghi, dhi, dni: (T,) W/m2; zen, azm: (T,) radians (pvlib convention:
        azimuth clockwise from north). Returns (T,) array."""
        gu, sb = self.rear_parts(ghi, dhi, dni, zen, azm)
        return np.clip(albedo * gu + sb, 0.0, None)


def prepare_weather_nasa_power(csv_path, tz='Etc/GMT+10'):
    """Load the NASA POWER hourly CSV; returns a DataFrame indexed by local
    time (hour midpoints) with GHI, DHI, DNI, T2M, WS10M.
    Timezone amended 2026-12-11 (A17, independent recomputation commissioned
    by the author): the CSV is labelled
    LST but its 2019-06-01 hourly GHI values match the NASA UTC series
    shifted by 10 h, so the series is UTC-10, not UTC-9; the program used
    Etc/GMT+9 (UTC-9) and was off by one hour in weather vs solar position.
    """
    df = pd.read_csv(csv_path, skiprows=13)
    times = pd.to_datetime(df[['YEAR', 'MO', 'DY', 'HR']].rename(
        columns={'YEAR': 'year', 'MO': 'month', 'DY': 'day', 'HR': 'hour'}))
    times = times + pd.Timedelta(minutes=30)
    out = pd.DataFrame({
        'ghi': df['ALLSKY_SFC_SW_DWN'].values,
        'dhi': df['ALLSKY_SFC_SW_DIFF'].values,
        'dni': df['ALLSKY_SFC_SW_DNI'].values,
        't2m': df['T2M'].values,
        'ws': df['WS10M'].values,
    }, index=times)
    out.index = out.index.tz_localize(tz)
    return out


def solar_position(times, latitude, longitude):
    """pvlib SPA solar position; returns zenith, azimuth in radians."""
    sp = pvlib.solarposition.get_solarposition(times, latitude, longitude)
    return np.radians(sp['zenith'].values), np.radians(sp['azimuth'].values)


def front_poa(ghi, dhi, dni, zen, azm, tilt_deg, sazm_deg=180.0, dni_extra=None):
    """Perez transposition front-plane POA irradiance (W/m2). dni_extra is the
    extraterrestrial DNI (W/m2) required by the Perez model."""
    res = pvlib.irradiance.get_total_irradiance(
        surface_tilt=tilt_deg, surface_azimuth=sazm_deg,
        solar_zenith=np.degrees(zen), solar_azimuth=np.degrees(azm),
        dni=dni, ghi=ghi, dhi=dhi, dni_extra=dni_extra, model='perez')
    # pvlib 0.16.1 returns a dict; poa_global is a Series when any input is
    # a Series and an ndarray when all inputs are ndarrays — np.asarray
    # handles both (found 2026-12-10 while verifying pike_model.py).
    poa = np.asarray(res['poa_global'])
    # Perez returns NaN for near-horizon night hours (GHI = 0); those are 0.
    # Any NaN at GHI > 0 is a real failure, not night.
    night_nan = np.isnan(poa) & (ghi <= 0)
    day_nan = np.isnan(poa) & (ghi > 0)
    if day_nan.any():
        raise ValueError(f'Perez returned NaN at {day_nan.sum()} daytime hours')
    poa = np.where(night_nan, 0.0, poa)
    return np.clip(poa, 0.0, None)


def faiman_cell_temp(t_amb, g_eff, ws, U0=25.0, U1=6.84):
    """Faiman cell temperature (degC)."""
    return t_amb + g_eff / (U0 + U1 * np.clip(ws, 0.0, None))


def dc_power(p_flash_w, g_eff, t_cell, gamma_pct_per_c):
    """DC power (W). gamma in %/degC (negative)."""
    return p_flash_w * (g_eff / 1000.0) * (1.0 + gamma_pct_per_c / 100.0 * (t_cell - 25.0))


def ac_power(p_dc, eff=0.97, p_ac_max=290.0):
    return np.minimum(eff * np.clip(p_dc, 0.0, None), p_ac_max)
