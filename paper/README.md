[Project](../README.md) · **English** / [简体中文](README.zh-CN.md) · [English Word draft](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Draft_EN.docx)　·　[Chinese Word draft](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Draft_CN.docx) · [Supplementary methods in Chinese (HTML)](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Supplement.html)

# Reconstructing large 3D deformations of a soft tactile finger from a single internal camera using local multiview supervision

**Research manuscript · Draft**  
[Peak measurements](../evidence/strata/peaks_by_video.csv) · [Displacement bands](../evidence/strata/strata_summary.csv) · [Matched observations](../evidence/triplets.csv)

**Abstract**  Pressing an unsupported soft finger produces both local indentation and bending of the finger as a whole. We study how an internal view of the textured core can reveal this motion of the outer sleeve. During training, stereo marker observations, single-view contours and local 3D displacements share one unloaded material template. At inference, a single network uses an endoscopic sequence and its unloaded reference to estimate 3D displacements at 3,649 material vertices. The cylindrical loading experiments covered nominal actuator travel from 0 to 25 mm. In the 11 recordings with local 3D supervision, all at 15 mm of travel, the external vision teacher estimated peak inward displacements of 9.68–11.58 model mm per recording, equivalent to 55.3–66.2% of the unloaded radius. When entire recordings were held out, predicted peaks differed from teacher peaks by 0.466 model mm on average in absolute value. In 39 recordings of oblique loading on the cap, adding other stereo markers reduced the teacher’s 3D error at withheld markers from 0.352 to 0.243 model mm. At two withheld markers in the cylinder group, the endoscopic prediction differed from the teacher by 0.147 model mm and from stereo observations by 0.754 model mm. These results support tracking large surface motions from a single internal camera while showing why agreement with a teacher and agreement with observed motion must be assessed separately.

**Keywords**  Optical tactile sensing · large deformation · soft finger · endoscopy · material coordinates · local 3D supervision

![Figure 1](action156.png)

**Figure 1.**  Synchronized replay of a held-out 75° tilt. From left to right, the endoscopic input, the predicted surface, and the stereo and side views used for evaluation. The dashed outline is the unloaded surface. The trace and colors show inward motion along the unloaded normals. The peak in this frame is 7.44 model mm.

## 1 Introduction

The side of a robotic finger facing a grasped object is often occluded. Determining where the pad indents and whether the tip deflects requires a common frame for local motion and global bending. We study a hollow compliant finger. An internal camera observes the textured core throughout loading, but the outer sleeve separates from the core near the clamp. Their displacements can differ.

### 1.1 Measuring material motion under large deformation

GelTip localizes contact on the body and tip of a finger. The 0–15 mm translations in its experiments specify the loading location.[^1] DelTact evaluates texture tracking at contact depths of 5 and 10 mm.[^2] DenseTact 2.0 estimates surface shape and force from images of a hemispherical fingertip.[^3] Here a long, unsupported finger bends as it indents. Nominal actuator travel reaches 25 mm on the cylinder, but it includes finger deflection and cannot be compared directly with local indentation depth. We track material points along unloaded surface normals. In the 11 recordings with local 3D supervision, the median peak inward displacement reached 63.4% of the unloaded radius, quantifying motion relative to finger size.

Wang et al. use an external RGB-D camera to supervise 3D shape estimation for soft objects.[^4] Guo et al. estimate finger geometry from the poses of three internal rigid marker plates.[^5] PneuGelSight transfers optical and dynamic simulations to a pneumatic finger.[^6] We use observed paint markers to preserve material correspondence. Two matching silhouettes may conceal tangential motion. Where only one boundary is visible, we supervise its projection.

### 1.2 Observability and research questions

Let uᵢ be the displacement of vertex i of the unloaded mesh. For marker m on a fixed triangle Fₘ, we store its barycentric weights λ at rest. With Pᵢ denoting the unloaded vertex position, linear interpolation gives

```math
P_m=\sum_{i\in F_m}\lambda_{mi}P_i,\quad u_m=\sum_{i\in F_m}\lambda_{mi}u_i,\quad \sum_{i\in F_m}\lambda_{mi}=1.\tag{1}
```

Projecting the marker allows direct comparison of pixel displacements between two frames. In an undistorted pinhole camera, let P = (X, Y, Z) be the point in camera coordinates and let f and c denote focal lengths and principal point. Differentiating with respect to a scale factor k gives

```math
\pi(P)=(f_x X/Z+c_x, f_y Y/Z+c_y),\quad \pi(kP)=\pi(P),\quad D\pi(P)\,P=0 \quad(k>0).\tag{2}
```

A single image provides two independent constraints. Motion along the viewing ray leaves the projection unchanged. Motion measured normal to an apparent contour gives just one component. For two noncollinear rays to the same material point the two null spaces intersect only at zero. Smaller angles between the rays increase sensitivity to pixel noise. The point of tangency moves with the viewpoint, so matching contour pixels by column alone does not establish a stereo correspondence.

We ask two questions. First, once single-view contours and markers are available, can additional stereo markers reduce error along the viewing ray of a material point excluded from fitting? Second, when the model sees only endoscopic images, how closely does agreement with the teacher track agreement with stereo observations? We withhold one marker at a time for the first test. For the second we hold out entire recordings and compare paired observations of the same points at the same times.

## 2 Constructing local 3D supervision from multiview recordings

<a name="hardware"></a>

### 2.1 Fabrication, imaging and unloaded material coordinates

The loading platform comprises a three-axis positioning system, a two-axis fixture and a tactile finger (Fig. 2). The E02 indenter travels along the vertical axis of the machine and has a hemispherical tip 5 mm in diameter. Rotation A about the longitudinal axis of the specimen changes which material region faces the indenter. Tilt B about the Y axis of the fixture changes the angle of incidence relative to the finger axis. We used B = 90° for loading the cylindrical section and B = 45°, 60° and 75° for off-axis loading of the hemispherical cap. In the main experiments, the finger had no support underneath, allowing it to bend under local indentation.

![Fig](../figures_en/rig.png)

**Fig. 2.**  CAD model of the test rig and specimen. (a) Two-axis fixture, clamp and vertical indenter. (b) Orthographic side view at A = 0° and B = 60°. The dashed line marks the specimen axis. The gap between the indenter and the surface is shown only to illustrate the loading direction.

The finger uses two silicone formulations. The textured hollow core has a nominal hardness of Shore A 40 and a nominal wall thickness of 3 mm. The opaque black sleeve has a nominal hardness of Shore A 0. It is formed using a two-part outer mold and a mandrel. Its nominal thickness is 1.8 mm along the cylindrical wall and dome, increasing to 2.8 mm at the flared opening. The opening is stretched by hand and bonded to the housing, leaving a gap between the sleeve and the core near the base.

The internal camera is a 3.5 mm diameter N735 module with an OV9734 image sensor. We selected the lens marketed as the 140° “distortion-free” option.[^7] The installed field of view and residual distortion were not independently measured. The endoscope observes the texture of the core. A side camera records the lower contour and paint markers on the sleeve. Both cameras record at 1280 × 720, with USB identifiers 0BDA:D561 and 32E4:9422, respectively. The overhead OAK-D-S2-FF captures five monochrome stereo pairs per second at 640 × 400 pixels per eye. The external views are used only for supervision and evaluation.

The Z axis points from the clamp toward the rounded tip, and the negative Y direction defines the zero azimuth in material coordinates. We fitted the radius R = 17.510 and the axial coordinate of the sphere center z₀ = 64.443 to the stereo silhouettes in unloaded frame 9 of recording T10. Lengths are expressed in model millimeters. The radius of the cylindrical section and the cross-sectional profile of the hemispherical cap are given by

```math
S(v)=a^2(3-2a),\quad a=\mathrm{clip}(v,0,1),\quad r(z)=R+3.04\,[1-S((z+1)/15)].\tag{3}
```

```math
P^0(z,\theta)=(r\sin\theta,-r\cos\theta,z),\qquad (r,z)=(R\cos\beta,z_0+R\sin\beta).\tag{4}
```

We sampled 41 equally spaced rings along the cylinder from −3 to z₀ and used β = jπ/34 for the cap, with j ranging from 1 to 16. With 64 points per ring and one additional point at the pole, the mesh contains 3,649 vertices and 7,232 triangles. The 768 vertices with analytical coordinates z ≤ 17 form the fixed set.

### 2.2 Separating assembly deviations, time offsets and clamp motion

Manual bonding causes the axial position of the rear edge of the sleeve to vary around the circumference. We estimated this position separately along each of 64 longitudinal lines by fitting the sleeve–mount boundary in three views and penalizing second differences around the circumference. The fitted rear edge ranged from 0.812 to 5.245 along the axis. The correction decayed toward the tip, reaching zero at z = 17. A seven-knot spline then corrected the unloaded lower contour by at most 0.406 model mm. We denote the resulting template for the mounted sleeve by P and exclude these corrections from the displacement under load. Each installation has its own external camera projection parameters, while vertex indices remain consistent across recordings.

![Fig](../figures_en/teacher_flow.png)

**Fig. 3.**  Use of multiview observations for training and verification. The green branches provide two forms of training supervision. The orange branch excludes the 3D observation of the material point under test, refits the model and then scores the prediction at that point.

For the cylinder trials, we matched each stereo frame to the closest endoscopic and side-view frames in host time. The side camera was repositioned for the additional cap trials, so we also estimated time offsets by group from release events. For each stream, we normalized the image change relative to its reference and locally fitted a piecewise linear curve comprising a zero baseline and a sloped segment. Their junction defines the transition time τ. Taking the stereo stream O as the time reference, we computed the median time difference across qualifying events e at each pair of A and B settings.

```math
\delta_c=\mathrm{med}_e(\tau_{ce}-\tau_{Oe}),\qquad j^*(i,c)=\mathrm{arg\,min}_j\left|t_{cj}-\delta_c-t_{Oi}\right|.\tag{5}
```

We required at least 6 events, an absolute offset below 150 ms and a median absolute deviation of at most 45 ms. The residual timing tolerances were 50 ms for the endoscope and 25 ms for the side camera. Of 14,303 time points, 990 lacked a qualifying side-view frame. On a separate set of 135 held-out release events, the mean absolute time difference relative to stereo decreased from 26.62 to 13.67 ms for the endoscope and from 17.62 to 17.10 ms for the side camera. The 90th percentile for the side camera increased from 35.27 to 38.00 ms. These differences measure the timing of image responses and include variation in elastic recovery across regions.

#### 2.2.1 Binding paint markers in the original images to unloaded mesh triangles

In the additional cap trials, for example, we tracked up to six stereo paint markers per frame. We rectified the images using the stereo calibration stored during acquisition, searched by normalized correlation with unloaded reference patches and refined each match independently using 7 × 7 and 11 × 11 windows. Tracking from the reference left image to the current left image and then to the current right image should yield the same position as tracking directly through time in the right view.

Both windows had to yield a correlation coefficient of at least 0.85 and a grayscale standard deviation of at least 8. The forward–backward error, cycle-consistency error and position difference between window sizes each had to be at most 0.5 px. Vertical disparity in the rectified images could not exceed 0.8 px. We then undistorted the accepted points in the original images and converted them to normalized homogeneous coordinates. In the left camera frame, the left and right projection matrices are [I | 0] and [R | t], respectively.

```math
\tilde p_L\times [I\mid 0]\,\tilde X=0,\qquad \tilde p_R\times [R\mid t]\,\tilde X=0,\qquad X=\tilde X_{1:3}/\tilde X_4 .\tag{5a}
```

We stacked two independent equations from each view, took the right singular vector associated with the smallest singular value as the homogeneous position and divided by its last component. We required positive depth in both cameras and a maximum reprojection error of 0.5 px across the two original images. This error measures the geometric consistency of a correspondence. Both cameras could still track the same incorrect paint marker.

For each loading action, we first required at least four qualifying preloading images. The 90th percentile of 3D distances from the coordinate-wise median had to be at most 0.8 model mm. We then removed isolated jumps. For example, two successive qualifying observations could support each other if their time separation was at most 0.41 s and the 3D step was smaller than 1.15 + 18Δt, with Δt in seconds. This procedure can access adjacent frames and is confined to offline teacher construction.

### Unloaded pose and persistent material point identity

We retained the factory intrinsics and relative pose of the stereo pair. We jointly used silhouette rays in the unloaded state and marker-to-surface distances to estimate the fixture orientation, then refined it for each pose. The side camera lacked an independent calibration. We used preloading silhouettes and sparse marker correspondences to estimate focal length, radial distortion and pose-specific extrinsics by least squares with soft penalties. Of three sets of priors tested, the primary mapping used an initial focal length of 700 px and a radial distortion coefficient of −0.18. These values specify the initialization and do not represent measured camera parameters after fitting.

Transforming a preloading stereo position into the template frame gives q. For each candidate triangle, we compare the orthogonal projection, if it lies within the face, with the closest points on its three closed edges to solve

```math
(F_m,\lambda_m)=\mathrm{arg\,min}_{F,\lambda}\ \left\|q-\sum_{i\in F}\lambda_i P_i\right\|^2,\qquad \lambda_i\geq 0,\quad \sum_{i\in F}\lambda_i=1 .\tag{5b}
```

Binding also required at least three valid samples, a point-to-surface distance below 1.25 model mm, a maximum binding reprojection error below 2.5 px across both cameras and a triangle containing no fixed vertices. We retained the same face and barycentric weights throughout each action, without repeating the nearest-point search under load.

### 2.3 Deformation basis and observation residuals for the cylinder trials

Direct subtraction of the first frame would attribute load-induced clamp motion to silicone deformation. Let Rₜ and bₜ denote the rotation and translation from the clamp frame to the observation frame. We first transform the triangulated material point p back into the clamp frame, then compute its displacement relative to the preloading reference set for the same action.

```math
q_{mt}=R_t^{\mathsf{T}}(p_{mt}-b_t),\qquad y_{mt}=q_{mt}-\mathrm{med}_{s\in\mathcal{B}_m}(q_{ms}).\tag{6}
```

For the cap trials at B = 60°, we corrected baseplate drift before applying Eq. (6). We recovered the time-varying pose at 5,655 of 9,952 time points and required at least two valid time points in the reference set. We excluded this 3D score wherever the pose was unavailable. Trials at B = 45° and 75° retained their respective unloaded references. For the cylinder trials, we estimated three translations and a small rotation about X from six stereo edge displacements and eight coordinate components of four fixed points in the side view. We smoothed these estimates over time and indenter travel, incorporated clamp motion into each frame’s projection and applied the inverse transform to express the indenter in the clamp frame.

The cylinder teacher estimates 48 coefficients shared across vertices at each active time point. Each vertex has a basis matrix with three rows, and F denotes the fixed set.

```math
X_{it}=P_i+A_i a_t,\qquad A_i\in\mathbb{R}^{3\times48},\quad a_t\in\mathbb{R}^{48},\quad A_i=0\ \ (i\in\mathcal{F}).\tag{7}
```

Columns 1–12 expand four slowly varying scalar fields along the three coordinate axes to represent global bending and motion that varies across the cross section. Columns 13–42 expand ten local Gaussian kernels in three directions at locations along the finger axis and on either side. Columns 43–45 allow local indentation at the axial position of the indenter and at offsets of ±8 from that position. Columns 46 and 47 span two tangential directions near trackable side-view paint markers. Column 48 describes the shoulder of the indentation facing the side camera. We set the kernel centers and widths before solving. For example, a kernel centered at axial coordinate 55 with width 15 contributes one column per direction. At a distance of 15 from its center, its weight falls to approximately 61% of its central value before attenuation near the fixed end. These kernels define a displacement basis. The Gaussians in the next section serve a different purpose by rendering image intensities.

For view c and measured image point v, we interpolate the basis matrices at the three vertices of the triangle using Eq. (1). Taking the first frame as the reference, the 2D residual is

```math
e_{cmt}=\pi_{ct}(P_m+\bar A_m a_t)-\pi_{c0}(P_m)-(v_{cmt}-v_{cm0}),\quad \bar A_m=\sum_i\lambda_{mi} A_i .\tag{8}
```

The derivative with respect to the coefficients is the product of the projection Jacobian and the interpolated basis matrix. The projection includes lens distortion, and we evaluate its Jacobian by central differences at offsets of ±0.001 model mm. We differentiate the contour separately. Let λ be the fractional position at which a vertical scanline intersects a projected edge. The horizontal coordinate of the scanline remains fixed during differentiation, so the change in the vertical coordinate is

```math
\mathrm{d}y_*=(1-\lambda)\,\mathrm{d}y_1+\lambda\,\mathrm{d}y_2-\frac{y_2-y_1}{x_2-x_1}[(1-\lambda)\,\mathrm{d}x_1+\lambda\,\mathrm{d}x_2].\tag{9}
```

The final term accounts for sliding of the intersection along the edge. Omitting it would cause horizontal motion of an inclined edge to appear as vertical displacement of a material point. We identify the visible outer edges anew at each iteration. Regions occluded by the indenter or the cooling assembly supply no measured contour data.

### 2.4 From framewise initialization to a sparse solution over the full sequence

We first estimate the minimum indenter clearance from the unloaded mesh. A frame becomes active and can deform if the clearance is below 0.15. We also include frames with a clearance below 2.5 and a median motion above 1 px among the side-view reference markers. If fewer than two markers are available, we set marker motion to infinity, leaving only the clearance threshold of 2.5. For five recordings, we subtract mount translation before applying the onset criterion. We fix displacement at zero at all other times. The initial solution uses only geometric observations. We then construct constraints on the indenter–sleeve boundary, image intensity, optical flow and membrane deformation, and solve jointly over all active time points.

The intensity term uses surface texture to capture image information between paint markers. We adopt the front-to-back compositing rule of Gaussian splatting.[^8] Each Gaussian is centered on a sampled vertex, with standard deviations of 1.09 model mm in the tangent plane and 0.24 model mm along the normal. The visible intensities in the unloaded stereo images determine its color C. We composite in order of increasing depth, with d² denoting the squared Mahalanobis distance of a pixel from the projected center.

```math
\hat I=105+\sum_k\alpha_k(C_k-105)\prod_{j<k}(1-\alpha_j),\qquad \alpha_k=0.95\,\exp(-d_k^2/2).\tag{10}
```

The target intensity is the sum of the unloaded rendering and the observed intensity change, clipped to the interval from 0 to 105. We exclude pixels occluded by the tool in either frame. We update normals, depth order and visibility at each iteration. Within an iteration, we differentiate only with respect to translation of the centers. The Gaussians move with the mesh and have no independent trajectory parameters.

To limit the influence of mismatches, we assign each observation type a scale σ and a transition constant c. We multiply both the scalar residual and its Jacobian row by w, using the continuous limit at zero residual.

```math
\rho(e)=\frac{c^2}{\sigma^2}\left(\sqrt{1+(e/c)^2}-1\right),\quad w=\sqrt{\rho'(e)/e}=\frac{[1+(e/c)^2]^{-1/4}}{\sigma}.\tag{11}
```

The (σ, c) pairs are (0.78, 1.25) px for stereo contours, (0.5, 1) px for stereo markers and (40, 15) for intensity. Starting from the coefficients of the preceding frame, we perform four geometric updates for each active frame. Let J and e denote the weighted Jacobian and residual, and let Π denote the clearance projection defined in the next section.

```math
H_t^0=J_t^{\mathsf{T}}J_t+3I,\quad H_t^0\Delta_t=-J_t^{\mathsf{T}}e_t-1.8a_t,\quad a_t\leftarrow\Pi_{H_t^0}(a_t+0.78\Delta_t).\tag{12}
```

The initial solution identifies vertices visible in both frames of each adjacent pair. We track these vertices with bidirectional pyramidal Lucas–Kanade optical flow. The forward–backward error must be below 0.65 px in the side view and 0.43 px in each stereo view. Subtracting the observed flow from the change in projected position gives the interframe residual. This term constrains the motion of the same material point across adjacent frames, so temporal smoothness need not stand in for measured motion.

#### 2.4.1 Membrane constraints, temporal coupling and nonpenetration updates

Using a local orthonormal frame on each unloaded triangle, let Fₛ be the matrix formed by the two current tangential derivatives. The area stretch is the square root of the determinant of the tangential metric. Under local volume conservation, the thickness stretch is the reciprocal of the area stretch. Substituting this relation into the energy given by the sum of the squares of the three principal stretches minus three yields a membrane residual normalized by unloaded area.

```math
\|r_F\|^2=\frac{A_F^0}{\sum_K A_K^0}\left(\mathrm{tr}\,C_F+\frac{1}{\det C_F}-3\right),\qquad C_F=F_s^{\mathsf{T}}F_s .\tag{13}
```

For in-plane principal stretches λ₁ and λ₂, the trace of the metric is the sum of their squares, and its determinant is the square of their product. In the unstretched state, all three principal stretches equal 1 and the residual vanishes. Rigid rotation leaves the tangential metric unchanged. Equation (13) therefore permits overall rotation while penalizing in-plane stretch and element degeneration. It uses the assembled state as its reference. We did not identify the elastic moduli of the inner and outer silicone layers, bonding prestress or interfacial friction.

Stacking the basis matrices of the N nonfixed vertices gives S. For the coefficient sequence, we compute first differences scaled by the actual frame intervals and differences between consecutive first differences. We weight both by the magnitude of indenter motion to reduce smoothing during rapid motion. We multiply the first differences by 4.5 and the second differences by 3.6, then divide each by √(1 + x²). Here x is the corresponding difference of the local axial displacement of the indenter, normalized by 0.55 for first differences and 1.5 for second differences. Restricting the weighted difference matrix to its active columns gives L. The matrix of the temporal quadratic form is

```math
G=(L_{\mathcal{A}}^{\mathsf{T}}L_{\mathcal{A}})\otimes(S_f^{\mathsf{T}}S_f/N_f+0.04I).\tag{14}
```

The subscript f denotes the nonfixed set, and A denotes active time points. We stack the membrane residuals of all faces into rₜ and denote their derivative by Dₜ. Jₜ and eₜ contain the qualifying observations within each frame. The subscript LK denotes interframe optical flow. We assemble a diagonal block Bₜ and a right-hand vector kₜ at each time point, then solve the system for the full sequence.

```math
B_t=J_t^{\mathsf{T}}J_t+2600 D_t^{\mathsf{T}}D_t+1.6I,\quad k_t=-J_t^{\mathsf{T}}e_t-2600 D_t^{\mathsf{T}}r_t-1.25a_t .\tag{15}
```

```math
H=\mathrm{blkdiag}(B_t)+J_{\rm LK}^{\mathsf{T}}J_{\rm LK}+G,\qquad H\Delta=\mathrm{stack}(k_t)-J_{\rm LK}^{\mathsf{T}}e_{\rm LK}-Ga .\tag{16}
```

The factor 1.25 on the right represents coefficient shrinkage. The additional 0.35 in the factor 1.6 on the left damps the update. After temporal stacking, each frame contributes a 48-dimensional diagonal block. Optical flow couples adjacent frames, and second differences extend the coupling by at most one more frame. This structure permits a direct sparse solve for the increments over the full sequence. We apply a trial update of 0.68 times the increment. We cast 43 parallel rays from the center of the spherical tip and four concentric circles, and take the minimum axial clearance g. If g falls below 0.115, we correct the update in the direction of least cost under the metric of the current diagonal block.

```math
a'_t\leftarrow a'_t+\frac{0.132-g}{d_g^{\mathsf{T}}H_{tt}^{-1}d_g}H_{tt}^{-1}d_g,\qquad d_g=\nabla_{a'_t}g .\tag{17}
```

Equation (17) follows from minimizing the quadratic cost of the correction subject to a linearized clearance of 0.132. We allow up to 12 corrections per frame and relinearize at each iteration. The full sequence undergoes 5 iterations of reweighted Gauss–Newton updates. A fixed iteration count offers no guarantee of global optimality. In addition to the discrete ray tests, we check face intersections, swept motion between frames and face orientation.

### 2.5 Local 3D labels and projection constraints for the cap trials

We stored the 48-dimensional coefficient vectors for all 11 cylinder recordings. In the 10 recordings other than B05, we subsequently corrected the indentation shoulder in the side view. Holding the full-sequence solution fixed, we fitted one amplitude per frame for a local kernel acting along Y, using valid boundary columns outside the held-out set as targets. We ran 6 iterations of bounded linear least squares, limited the amplitude to ±0.9 and set it to zero wherever observation support was lacking. The final labels are the displacements of the corrected mesh relative to the first frame.

To qualify, a vertex must be outside both the fixed set and the indenter core. In at least two views, it must simultaneously pass checks for field of view, surface orientation, self-occlusion, tool occlusion and observed color. In the indenter frame, the core spans radial distances up to 7 and axial coordinates from −12 to 7. We withheld stereo markers M03 and M05, side-view markers S14 and S16 and nine columns along the lower contour from the corresponding marker or contour fits. These held-out observations share the recordings and camera calibrations used for fitting.

The indenter often occludes the apex in the cap trials. Lifting a single-view contour directly into 3D would assign an arbitrary depth to the null space in Eq. (2). We therefore preserve the dimensionality of contour observations in the image. For a point bound before loading, let ν denote the unit contour normal, d the scan direction and Δℓ the displacement along the scanline. The projected point and the scanline intersection should have equal displacement along the normal.

```math
J_{\ell}=\frac{\nu^{\mathsf{T}}D\pi\,R}{\nu^{\mathsf{T}}d},\qquad \Delta\ell\simeq J_{\ell}u(P).\tag{18}
```

To limit error amplification at nearly tangential intersections, the dot product of the contour normal and the scan direction must exceed 0.70 in the stereo views and 0.72 in the side view. The corresponding binding reprojection errors must be below 2 and 4 px, respectively, and the template distances must be below 0.14 and 0.15 model mm, respectively. We precompute the projection derivatives at the unloaded positions. Changes in the visible surface during large motions can therefore introduce linearization errors. We retain two image-plane components for each side-view marker and three spatial components for each stereo marker.

**Table 1.**  Counts of valid point observations across 387 loading actions in the cap trials. Each of the last two columns covers a spatial subset of the preceding column.

| Observation | Full surface | Cap | Distal 5 model mm |
| --- | ---: | ---: | ---: |
| Stereo 3D markers | 28,941 | 348 | 0 |
| Side-view 2D markers | 38,480 | 3,071 | 0 |
| Visible stereo contours | 915,623 | 417,911 | 127,781 |
| Visible side contours | 66,950 | 12,751 | 8,569 |

All 348 3D point observations on the hemispherical cap came from B = 60°, and the most distal axial coordinate was 67.833. Two types of contour observations were available near the apex, but no stereo 3D markers qualified there. Multiple views can therefore constrain the shape of the apex, while the lack of observed markers precludes calculating a 3D displacement error in this region.

### 2.6 Bending supervision and leave-one-marker-out evaluation for the cap trials

When the cap is loaded, local deformation near the indenter and bending of the entire finger both contribute to the projected lower contour in the side view. To estimate bending over a larger region, we define s as the normalized axial coordinate from the most distal point of the fixed set to the pole, clipped to the interval from 0 to 1. We construct four low-order functions and thirteen local functions.

```math
\phi(P)=[5s,3s^2,2sx/17.5,2sy/17.5,\{2\min(3s,1)e^{-\|P-c_j\|^2/(2\cdot14^2)}\}_{j=1}^{13}].\tag{19}
```

The first four terms allow for offsets that grow along the axis, bending and variation across a section. We place local kernels at 60° intervals on two rings at axial coordinates 46 and 67, with respective radii of 17.5 and 17.3. The final kernel is at the pole. Expanding each function independently along the three coordinate axes gives 51 coefficients. For points bound to the mesh, we interpolate the basis values at the three vertices of the corresponding face using barycentric weights. For side-view markers, we evaluate the basis directly at their material positions.

Let Hⱼ denote the linear operator for observation j. For a stereo 3D point, we use the three rows of the displacement basis directly. For a side-view marker, we premultiply the basis by the two-row projection Jacobian. For a contour observation, we premultiply by the single row in Eq. (18). Let yⱼ be the observation and Wⱼ its weight. Minimizing the sum of weighted squared residuals and squared coefficients gives

```math
\left(I_{51}+\sum_j H_j^{\mathsf{T}}W_jH_j\right)a=\sum_j H_j^{\mathsf{T}}W_j y_j,\qquad u(P)=(\phi(P)\otimes I_3)a .\tag{20}
```

The matrix on the left is positive definite for nonnegative weights. Even if motion in one direction is entirely unobservable, regularization still gives a unique numerical solution. A successful solve alone therefore provides no evidence that the estimated depth is reliable. We remove all three components of the marker under test, refit the coefficients using the remaining observations and project the error vector onto the unit ray from the side camera’s optical center to the unloaded marker position.

### Bending fields for training and for held-out marker evaluation

Stereo markers, stereo contours and at least three side-view markers on the cylindrical section constrain the bending field used for training. We apply supervision only at sample points with axial coordinates between 41 and 74 where the dot product of the unloaded normal and the nominal loading normal is below 0.45. This restriction reduces the risk that the low-frequency field will dictate the shape of the local indentation.

The leave-one-marker-out experiment fixes the spatial basis and regularizer across three input configurations. We start with the side-view contour, add side-view markers, then add the remaining stereo markers. The reference scales for 3D markers, 2D markers and contours are 0.35 model mm, 2.4 px and 3.4 px, respectively. Each weight is the reciprocal of the squared scale. For each type of side-view observation, we further multiply the weight by 6 divided by the larger of 6 and the number of samples of that type. At B = 60°, we apply additional factors of 0.4 to side-view markers and 0.5 to side-view contours. Of 22,755 candidate point observations with at least three remaining stereo markers, 20,621 also had side-view contour data for evaluation on a common set.

## 3  From a single endoscopic image sequence to the displacement field of the outer sleeve

### 3.1  Rotation of ring features derived from image motion

When the finger rotates about its axis, the same type of motion appears at a different azimuth in the endoscopic image. To train a single network on recordings at different azimuths, we decompose texture motion into a radial profile of ring means and low-order angular harmonics. We apply the same grayscale crop to the unloaded and current images, retaining columns 376–887 and rows 64–575 inclusive, with zero-based indexing. We resample each crop to 256 × 256 pixels by area averaging, multiply the intensities by 1.55, and clip them at saturation.

We use dense inverse search (DIS) optical flow[^9] to estimate pixel displacements from the unloaded image to the current image and in the reverse direction. We sample 24 directions on each of 14 rings centered on the image, with radii of 15, 23, 30, 37, 43, 49, 54, 62, 70, 79, 87, 96, 106, and 117 px. Let f denote the forward flow. The weight w decreases with the forward–backward consistency error.

```math
p_{rj}=(128,128)+r\,e_j,\qquad e_j=(\cos\theta_j,\sin\theta_j),\quad \theta_j=2\pi j/24.\tag{21}
```

```math
f=F_{0t}(p),\quad w=\left(1+\|f+F_{t0}(p+f)\|^2/9\right)^{-1},\quad a_r=\frac{\sum_j w f}{12\max(1,\sum_j w)}.\tag{22}
```

When the forward and backward tracks correspond to the same physical point, the two displacements sum to nearly zero. A discrepancy of 3 px halves the weight. The two-dimensional mean flow on each ring retains the direction of motion. We also construct a three-channel motion signal A = w(fₓ, fᵧ, f·eⱼ)/6 and an intensity difference signal B smoothed with a 13 × 13 Gaussian kernel of standard deviation 3. We divide the intensity difference by 16 and leave it independent of the optical flow weight. For each channel C, we compute

```math
\widehat C_{rk}=\frac{1}{24}\sum_{j=0}^{23}C_{rj}\exp(-\mathrm{i}k\theta_j).\tag{23}
```

For a real signal, conjugate symmetry determines the negative-frequency coefficients. For motion, we retain the real parts of orders 0–3 and the imaginary parts of orders 1–3, giving 7 values per channel per ring. For intensity differences, we retain harmonics through order 4, giving 9 values per ring. Each frame thus contributes 28 components from ring means, 294 motion spectral components, and 126 intensity difference spectral components, for a total of 448 features.

#### 3.1.1  Why both angular phase and vector direction require correction

Under load, the inner rings can move in the opposite direction to the outer rings. Let μ denote the mean over all rings and o the mean over the outermost six. We compute the dominant direction φ from the directional disagreement and the magnitude of the outer-ring mean. The subscript and superscript on square brackets give the lower and upper clipping bounds.

```math
\lambda=[1-\cos(\mu,o)]_0^1[\|o\|/0.29]_0^1,\qquad \varphi=\arg((1-\lambda)\mu+\lambda o)-\pi/2.\tag{24}
```

#### 3.1.2  Orientation normalization and the initial loading state

Let R denote a planar rotation. We rotate the in-plane flow vector and apply only an angular phase correction to the scalar radial component and the intensity difference.

```math
\widehat A'_{rk}=e^{\mathrm{i}k\varphi}\,\mathrm{diag}(R_{-\varphi},1)\widehat A_{rk},\quad \widehat B'_{rk}=e^{\mathrm{i}k\varphi}\widehat B_{rk},\quad a'_r=R_{-\varphi}a_r .\tag{25}
```

For a relative image rotation ψ equal to an integer multiple of the angular sampling interval, an ideal ring signal undergoes a circular shift. Its coefficient of order k acquires a phase factor exp(−ikψ). The two-dimensional flow vector also rotates by ψ. If the dominant direction increases by ψ, the phase factor and inverse rotation in Eq. (25) cancel these two changes, respectively. This argument requires a well-defined dominant direction and assumes that flow estimation and sampling are equivariant to image rotation. Camera decentering, occlusion, and texture changes can violate these conditions. We retain the dominant direction to rotate the predicted displacements back into the material frame.

![Figure 4](../figures_en/model_flow.png)

**Figure 4.**  Reconstruction of the complete mesh from endoscopic images. The two frames share an encoder. The first layer receives the initial loading statistics, and the output layer explicitly fuses two position parameters. The remaining components pass through the current-frame branch.

We define the response aₜ as the Euclidean norm of the first 322 motion components before normalization. We scale the 448 features according to this response and append 14 relative ring magnitudes, the response itself, the cosine and sine of the dominant direction, and three measures of photometric and motion intensity. The resulting descriptor has 468 dimensions. We store the actual frame τ at which the response first reaches 3. We clear this memory when the response falls below 0.45 and use the current frame whenever the memory is empty.

To reduce variability in the response at the first threshold crossing, we linearly interpolate the ring means between the two frames bracketing a response of 3. Let r denote the ratio of the norms of the concatenated ring means for rings 1–4 and 9–13, respectively, and let p denote the signed angular difference between the two group means. We define the two initial loading statistics as

```math
\eta_t=\left[\frac{a_t-0.45}{2.55}\right]_0^1\left[(9(r-1.3),12p)\right]_{-2}^{2}.\tag{26}
```

#### 3.1.3  Shared encoding and fusion of two position parameters

We concatenate the 468-dimensional descriptor and the two initial loading statistics to form z. The first layer applies separate linear transformations to the two parts and sums the results. Two hidden layers with 240 SiLU units each yield 32 outputs h. The current and initial loading frames share the same network parameters. To avoid angular discontinuities at ±π, we express the stored angle relative to the current direction and wrap the angular difference to its principal interval.

Let Δφ = φτ − φₜ, let σ denote the logistic function, and let W be a learnable matrix with two rows. Using zero-based indices and half-open intervals, we explicitly fuse only parameters 18 and 19, which encode axial and circumferential position, respectively.

```math
C_t=\left[\frac{\cos(\Delta\varphi)-0.72}{0.23}\right]_0^1\left[\frac{a_t-2}{3}\right]_0^1,\quad w_t=0.8\,C_t\,\sigma\left(2.75(\eta_{t,1}-0.4)+W(z_\tau-z_t)\right).\tag{27}
```

```math
\tilde h_{t,18:20}=h_{t,18:20}+w_t\odot(h_{\tau,18}-h_{t,18},\,\mathrm{wrap}(h_{\tau,19}-h_{t,19}+\Delta\varphi)).\tag{28}
```

Each of the two weights is bounded above by 0.8. Explicit position fusion is disabled when the dominant direction changes excessively or the response falls to 2 or below. The two initial loading statistics continue to influence the other outputs through the first layer until the memory is cleared. This separates the memory of the initial loading position from the current bending amplitude.

### A worked example using the publicly available inputs

The action shown in Fig. 1 comprises a sequence of 42 feature vectors. With one-based indexing, the response is 2.345 in frame 11 and 4.965 in frame 12. Interpolating between the two responses at the threshold gives a fraction of approximately 0.250. The interpolated ring means therefore assign approximately 75% weight to the earlier frame and 25% to the later frame, while the stored encoder input comes from frame 12. The response falls to 1.291 in frame 32, disabling explicit fusion in Eq. (27), and to 0.214 in frame 33, clearing the memory. Frame numbers here refer to row numbers in the public sequence. The initial reference is in row 3.

### 3.2  A common meridional coordinate for the cylindrical wall and hemispherical tip

We define the local kernel center c by its meridional position s and azimuth θ. The coordinate s follows the axial coordinate along the cylinder and accumulates arc length beyond the junction with the hemisphere. The following equations use the fused outputs h, a radius of 17.51, and an axial coordinate of 64.443 for the sphere center. The angle α is the central angle subtended by the hemispherical arc from the junction, and n is the surface normal at the kernel center.

```math
s=24+68\sigma(0.82h_{18}+0.43),\quad \theta=h_{19}+0.176,\quad \alpha=[(s-z_0)/R]_0^{1.568}.\tag{29}
```

```math
n=(\sin\theta\cos\alpha,-\cos\theta\cos\alpha,\sin\alpha),\quad c=(Rn_x,Rn_y,\min(s,z_0)+R\sin\alpha).\tag{30}
```

As the center approaches the junction from the cylinder, its derivative with respect to s is the axial unit vector. On the hemispherical side, the radial derivative contains sin α and tends to zero, while the axial derivative cos α tends to 1. The center trajectory is thus continuously differentiable at the junction. This property establishes continuity of the parameterization alone. It does not identify the physical contact point.

#### 3.2.1  How 32 outputs drive 3,649 vertices

We rotate the template into a frame aligned with the dominant direction, evaluate displacement at each vertex or specified continuous material location, and rotate the displacement back into the original frame. Of the 32 outputs, the first 18 control global and cross-sectional motion, the next 8 describe local indentation, and the final two groups of 3 control motion in the surrounding material and residual tip motion, respectively. The network applies the same decoding equations at every location.

Global motion. Let l = (z − 17)/(z₀ − 17), clipped to [0, 1.39], and let m be l clipped to [0, 1]. We use four basis functions, 1.5l² − 0.5l³, 4m²(1 − m)², the squared positive-part term [(l − 0.73)₊/0.64]², and l²/(l² + 0.12). Each multiplies a three-dimensional vector. Let X = x/R and Y = y/R, and denote the remaining six parameters by u, v, w, r, k, and d. We multiply the vector (wX + (r − k)Y, (r + k)X − wY, uX + vY + d(X² − Y²)) by the first basis function and add it to the sum of the four terms to obtain B.

Local motion. Let (x, y, z) denote the material location after alignment with the dominant direction. We set the transverse width to b = 5.8 + 6.4σ(h₂₀), the axial width to b multiplied by 0.7 + 0.65σ(h₂₁), and the depth parameter to δ = softplus(h₂₂ + 3.9). The kernel direction may deviate from the surface normal within a bounded range.

```math
D^2=\frac{(x-c_x)^2+(y-c_y)^2}{b^2}+\frac{(z-c_z)^2}{b_z^2},\quad d=\frac{n+0.22\tanh(h_{23:26})}{\|n+0.22\tanh(h_{23:26})\|}.\tag{31}
```

Let T = S((z − 17)/11). Outputs 26–28 give the displacement vector of the surrounding material, and outputs 29–31 give the tip vector q. The first local kernel produces inward motion along the corrected direction. A second, broader kernel permits lateral motion of the surrounding material. The final term allows the tip to undergo an additional displacement independent of the cylindrical segment.

```math
u'=g\left[B+T\left(-\delta d\,e^{-D^2/2}+v_c\,e^{-0.17D^2}\right)+\left([(z-z_0)/R]_0^1\right)^2\,q\right].\tag{32}
```

Let b₀ be the sum of the norms of the photometric spectrum and the ring-mean vector. The gain g is S((aₜ − 0.2)/0.35) multiplied by [0.2 min(aₜ, 26) + 0.8 min(b₀, 26)]/10. After rotating the displacement field back, we set displacements on the fixed set to zero. All material points thus share a single set of field parameters. Gradients of local residuals with respect to these parameters can affect other locations without providing additional observations there.

Let N and N⁰ denote the oriented area vectors of the same triangular face in the current and unloaded states. If the minimum of N·N⁰/‖N⁰‖² over the mesh falls below approximately 0.075, we repeatedly scale the frame displacement by 0.9. This ratio depends on both face rotation and area. It limits severe folding but cannot rule out all self-intersections. We compute inward normal displacement as the dot product of displacement and the unloaded inward unit normal. The location of its maximum, the kernel center, and the physical contact region have distinct interpretations.

### 3.3  Joint training with local supervision of different dimensionalities

During training, we query the same continuous field for each observation type and retain a separate validity mask for each. Let w denote the corresponding weight and b the robust scale. For example, given the local 3D teacher displacements U on the cylinder and a vertex validity mask V, we define

```math
\mathcal{R}_b(r;w)=\frac{\sum_iw_i(\sqrt{r_i^2+b^2}-b)}{\max(1,\sum_i w_i)},\quad \mathcal{L}_{V}=\mathcal{R}_{0.18}(\|u(P_i)-U_i\|;V_i).\tag{33}
```

We normalize by the number of valid elements in the batch. Missing observations contribute no gradient. For the lower edge of the cylinder, we interpolate the displacements of the two vertices on each edge and multiply the result by the projection row vector. We subtract the observed change in the lower edge and divide the residual by 6. For the hemisphere group, we query displacements directly at the continuous material locations to which the observations are bound. For stereo paint markers, we compare both 3D displacement vectors and changes in chord length between pairs of points. A shared rigid motion preserves the chord length. This term can therefore suppress errors due to rigid motion, although it cannot determine the overall displacement on its own.

For the hemisphere group, we compare marker displacements in pixels when the side camera is stable. In the absence of a stable reference, we retain only distances between point pairs that pass screening. Following Eq. (18), we divide the stereo and side-view contour residuals by 2 and 6.8, respectively, before applying the robust loss. We group the observations into 3D measurements, stereo edges, and side-view edges. During fine-tuning, their respective coefficients are 1.55, 0.72, and 0.61.

How do local labels influence the entire mesh? For a single gradient update, let θ denote the shared network weights, rⱼ an observation residual, Kᵢ the Jacobian of the prediction at location i with respect to θ, and Jⱼ the Jacobian of the residual with respect to θ. Even a single ordinary gradient step on this term alone can change the prediction at an unobserved vertex i.

```math
\Delta u_i\simeq -\eta\,K_i J_j^{\mathsf{T}}\nabla_{r_j}\mathcal{L}_j,\qquad K_i=\partial u_i/\partial\theta,\quad J_j=\partial r_j/\partial\theta .\tag{33a}
```

This first-order expansion in the learning rate illustrates the effect of parameter sharing. If the two Jacobians are orthogonal in parameter space, the observation has no first-order effect on the vertex. Similar directions couple the two locations. Training uses adaptive step sizes, and the predicted motion in unobserved regions still requires independent validation.

### Contact compatibility and geometric priors

For off-center loading of the hemisphere, we estimate the initial contact normal from the approach direction of the indenter. Expanding the spherical fingertip surface outward by 2.5 gives a sphere of radius 20.01. We project its center orthogonally onto the shaft axis before loading. If the perpendicular distance does not exceed the expanded radius, we move from the projection along the axis toward the approaching indenter until we reach the expanded sphere. The unit vector from the sphere center to this intersection gives a candidate normal at the instant of external tangency between the two spheres.

The intersection must be real, lie on the hemispherical portion, and have a normal facing the approaching indenter. When three or four preloading edges support this estimate, we blend the candidate normal with the nominal direction using a candidate weight of 0.65 or 0.85, respectively, and normalize the result. Otherwise, we retain the nominal direction. During the hold phase, we also penalize penetration into the spherical head and the tapered shaft shoulder. The shoulder radius varies with axial height above the indenter apex. It increases linearly from 2.5 to 4 over heights of 4–6 model mm and then to 6 over heights of 28–34 model mm. We compute penetration into this piecewise profile for each candidate vertex. The initial contact normal is used only during training and cannot determine the actual contact center during holding or unloading.

For the cylinder group, the fixture azimuth and axial position provide location cues. We rank pairs of hold frames at the same station and orientation by commanded travel. The peak inward displacement for the larger travel must exceed that for the smaller travel by at least 0.25. Any shortfall contributes to the loss. We also use the intercept of a fit between the early endoscopic response and commanded travel to correct the soft travel constraint. The fixture also deflects during commanded motion, so commanded travel cannot serve as a direct measurement of indentation depth.

### 3.4  Joint optimization, sampling, and model selection

Let H and C denote the hemisphere and cylinder training groups, respectively. We combine the observation and prior terms within each group, keeping the local 3D and lower-edge terms for the cylinder separate. The final two terms are the mean squares of the raw field parameters for the two groups.

```math
\mathcal{L}=\mathcal{L}_H+\mathcal{L}_C+1.26\,\mathcal{L}_V+0.44\,\mathcal{L}_{\mathrm{lower}}+0.003\,\overline{h_H^2}+0.002\,\overline{h_C^2}.\tag{34}
```

At each step, we draw 224 hemisphere frames, 480 primary cylinder samples, and 32 zero-travel samples, together with 48 local 3D frames and 240 lower-edge frames from the training fold. This gives 1,024 sample slots. A recording may appear more than once. We first compute the initial loading state in chronological order for each sequence and then randomly sample frames for training. Both the current frame and its reference come exclusively from the training recordings of the fold.

For most geometric extrema, we sample every sixth vertex in the nonfixed region, giving 481 points. The local 3D term uses all valid vertices. For the face quality term, we consider all triangular faces in each of the first 64 frames of the hemisphere batch and select the 6 faces with the lowest signed projected area ratios per frame. At inference, we decode all 3,649 vertices. Scoring uses only the intersection with the relevant observation masks.

If a fold lacks a cylinder training stream for local 3D data or lower-edge observations, we disable the corresponding direct loss term. When the 3D stream is absent, the coefficient of the travel prior increases from 0.09 to 0.31. When the lower-edge stream is absent, the coefficient of the endoscopically estimated backward-bending prior increases from 0.019 to 0.16. This strategy allows training with missing labels. It also means that holding out an azimuth changes both the mix of supervision and the strength of the priors.

### From shared pretraining to a model with initial loading memory

For each fold, we first train a shared model from scratch for 32 epochs using the 468-dimensional input. We then load the weights from the same fold and fine-tune for 16 epochs. We initialize the 1,420 new weights in the mapping of the two additional features and the fusion matrix to zero. The fixed fusion prior can still contribute. Fine-tuning updates all 179,532 parameters. We reset AdamW at the start of each stage, with initial learning rates of 0.0015 and 0.00072, respectively, and apply cosine decay over epochs. We set weight decay to 0.004 and clip the gradient norm at 4. Training runs for 64 steps per epoch, or 3,072 steps in total. We use the weights from the final epoch.

During development, we compared two losses for the initial contact direction using six folds defined by recording and tilt angle, plus two supplementary folds. The first penalizes differences between unit direction vectors, and the second penalizes deviations beyond a tolerance. After checking the prespecified constraints, we selected the first loss using a normalized composite error that weighted the two groups equally. We used this loss for all 13 outer folds. Selection took place once across the development comparisons and was not repeated independently within each outer training set. The Supplementary Methods list the masks, weights, and selection criteria.

## 4  Experimental design and evaluation

### 4.1  Holding out recordings, positions, and angles

The cylinder group comprised 528 recordings at 12 azimuths, with 67,919 inference time points. Only the recordings acquired on December 9 at A = 0° provided local 3D and lower-edge supervision. Of the 425 actions in the hemisphere group, 29 shallow presses showed no discernible change in intermarker distances, 7 showed changes in only one class of distances and coincided with validation stations, and 2 lacked a reliable static reference. The 387 actions retained spanned 53 recordings and 14,303 paired time points. The primary evaluation included 240 actions from 36 recordings with observations that passed quality screening and nominal travel of at least 8 mm. The remaining 126 shallow presses and 21 noncontact actions were retained in the dataset.

**Table 2.**  Grouped cross-validation. The entries give the test set size for each fold in order.

| Held-out unit | Folds | Cylinder videos | Primary cap actions | Shared videos |
| --- | ---: | ---: | ---: | ---: |
| Whole recording | 3 | 176 / 176 / 176 | 73 / 83 / 84 | 0 |
| Station | 3 | 203 / 129 / 196 | 94 / 96 / 50 | 5 per fold |
| Azimuth A | 4 | 198 / 127 / 105 / 98 | 115 / 41 / 42 / 42 | 0 |
| Tilt B | 3 | — | 31 / 167 / 42 | 0 |

We assigned station folds by taking the cylinder Y index or the sum of the two hemisphere grid indices modulo 3. When a recording contributed to both training and testing, the respective frame intervals did not overlap. For azimuth, we used 30° bins and assigned folds by taking the bin index modulo 4. The three tilt folds held out 45°, 60°, and 75° in turn. The protocols reused the same dataset, with a separate preloading reference for each segmented action.

![Figure 5](../figures_en/fold_flow.png)

**Figure 5.**  Training and evaluation by fold. External observations of held-out actions enter the scoring procedure only after the endoscopic predictions are complete.

### 4.2  Three error measures and the unit of resampling

Let y, t, and u denote material displacements from stereo observations, teacher estimates, and endoscopic predictions, respectively. We compute the errors in Eq. (35) on the set Ω of points matched by action, time, and material identifier.

```math
E(a,b)=\frac{1}{|\Omega|}\sum_{j\in\Omega}\|a_j-b_j\|_2,\qquad (a,b)\in\{(t,y),(u,y),(u,t)\}.\tag{35}
```

The first two terms measure how closely the teacher estimates and endoscopic predictions agree with the camera observations, respectively. The third compares the two directly. We pool valid point–frame pairs and then bootstrap the recordings 15,000 times with replacement. Paired comparisons use the same resampling indices. The intervals reflect only sampling variability with the predictions held fixed.

Inward displacement is the projection of the displacement vector onto the unloaded inward normal. For each cylinder recording, we identify the vertex with the largest inward displacement over the full sequence and use its unloaded coordinates. We compute the shortest angular distance between atan2(x, −y) and −A and compare the axial coordinate with the nominal position clip(134 − Y, 26, 66). For the hemisphere group, the perpendicular distance from the point of maximum inward displacement to the shaft axis during the hold phase serves only as a geometric diagnostic.

## 5  Results

### 5.1  Do other stereo material points add depth information to the side view?

On the same 2,830 side-view point–frame pairs, the errors of 2D affine extrapolation and reprojection of the 3D teacher estimates were 0.932 and 0.931 px, respectively. To test the component along the viewing ray directly, we held the 17 spatial basis functions and regularization terms fixed and left out one material point at a time, requiring at least three other stereo points to remain. The comparison covered 39 recordings, 297 actions, and 3,784 time points.

**Table 3.**  Teacher errors on the same 20,621 held-out point–frame pairs, in model mm.

| Fitting observations | 3D displacement error | Absolute error along side viewing ray |
| --- | ---: | ---: |
| Side contours | 0.573 | 0.261 |
| Side contours and markers | 0.352 | 0.155 |
| Both plus other stereo markers | 0.243 | 0.119 |

Adding the other stereo points reduced the 3D error in all 39 recordings and the error along the viewing ray in 35. The paired difference in 3D error was −0.109, with a 95% interval of [−0.206, −0.052]. The 330 point–frame pairs near the junction came from only two recordings. In this region, the error changed from 0.339 to 0.354. The overall improvement cannot be assumed to extend to this small region.

### 5.2  Endoscopic predictions under different holdout protocols

**Table 4.**  Out-of-fold results for the shared model. The first four metrics apply to the cylinder group and the last two to the hemisphere loading group.

| Held out | Angle (°) | Axial | Local 3D | Lower edge (px) | 3D marker | Side (px) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Recording | 1.562 | 0.825 | 0.314 | 0.394 | 0.345 | 1.167 |
| Station | 1.680 | 1.291 | 0.365 | 0.514 | 0.270 | 1.162 |
| Azimuth A | 2.211 | 0.962 | 0.786 | 1.309 | 0.353 | 1.163 |
| Tilt B | — | — | — | — | 0.347 | 1.058 |

Lengths are in model mm. Local 3D error is measured against the teacher and 3D marker error against stereo observations. The first three rows use seed 144003. The last row reports the mean over three initializations. Dashes indicate metrics that were not evaluated.

We defined a response as peak inward displacement exceeding 1 model mm. Under the whole-recording holdout protocol, all 427 recordings with nonzero travel elicited a response, and none of the 101 recordings with zero travel exceeded the threshold. Zero travel refers to the command setting. The recording-level bootstrap yielded a 95% interval of [1.408°, 1.724°] for the azimuth error.

In the whole-recording holdout, the lower edge, 3D markers, and side-view contour contributed 101,098, 21,650, and 49,683 point–frame pairs, respectively. Giving each recording equal weight yielded errors of 0.403 px, 0.296 model mm, and 1.226 px, respectively. The two averaging methods differed by 0.049 model mm for the markers.

In the azimuth holdout, all 11 cylinder recordings with local 3D labels belonged to fold 0, and the error increased in every one. Because both the local 3D labels and lower-edge supervision came exclusively from A = 0°, holding out this azimuth also removed both sources of training information. In the tilt holdout, the B = 45° and B = 75° subsets contained only A = 0°, and B = 75° was represented by a single recording. Both protocols confound changes in loading conditions with changes in the sampling distribution.

### 5.3  Does agreement with the teacher imply agreement with camera observations?

The local 3D error on the cylinder covered 11 recordings, 1,625 dynamic time points, and 816,083 valid vertex–frame pairs, corresponding to an average of 13.76% of vertices per frame. The mean error was 0.314 when weighted by valid vertex–frame pairs and 0.336 when weighted equally by recording. The recording-level bootstrap gave a 95% interval of [0.281, 0.362] model mm for the former. Figure 6 shows the temporal profiles.

![Figure 6](../figures_en/peak_trace.png)

**Figure 6.**  Inward displacement under the whole-recording holdout protocol. (A) Recording 1272 had the median absolute difference between sequence peaks. Each curve gives the maximum inward displacement within the common valid region at each frame. Gaps indicate missing observations. (B) The absolute difference between the maxima of the two curves, each taken over the full sequence.

To match spatial coverage, we used two held-out markers, M03 and M05, in the cylinder group. Of 3,250 candidate point–frame pairs, 2,565 passed quality screening. In the hemisphere group, 21,650 point–frame pairs were eligible for evaluating endoscopic predictions. We used the 15,603 pairs that also had leave-one-marker-out teacher estimates, spanning 225 actions and 2,880 time points.

**Table 5.**  Differences in 3D displacement for the same material points in the same frames under the whole-recording holdout protocol, in model mm.

| Scope | Videos | Pairs | Teacher vs. stereo | Endoscope vs. stereo | Endoscope vs. teacher |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cylinder withheld markers | 11 | 2,565 | 0.726 | 0.754 | 0.147 |
| Cap loading group | 36 | 15,603 | 0.250 | 0.316 | 0.283 |
| Of which on the cap itself | 2 | 181 | 0.343 | 0.429 | 0.435 |

On the two cylinder markers, endoscopic predictions and teacher estimates differed by only 0.147, yet each differed from the stereo observations by more than 0.7. The endoscopic error minus the teacher error was 0.028, with a paired 95% interval of [0.016, 0.039]. In the hemisphere loading group, the difference was 0.066, with an interval of [0.022, 0.107]. The points in the last row came from two recordings and were concentrated near the junction. They provide no validation at the crown.

Figure 6 compares two maxima over a common region of support. The peaks can occur in different frames or at different vertices. Fixing both location and time at the teacher peak yielded a mean absolute difference of 0.704 model mm across the 11 recordings. The first statistic measures agreement in peak magnitude. The second measures agreement in inward displacement at a specified material point and time.

#### 5.3.1 Magnitude and spatial distribution of large deformations

Actuator travel describes the motion of the loading stage. To quantify sleeve motion, define the outward unit normal nᵢ at a rest vertex by normalizing the sum of the incident oriented face area vectors. Project the teacher and predicted displacements onto −nᵢ to obtain the inward components d and d̂. The relative displacement ρ = d/R uses the unloaded radius R = 17.510 model mm. It captures both local indentation and global bending. It does not measure material strain or isolate the depth of the indentation relative to its surroundings.

The 528 cylinder recordings use nominal travel of 0, 5, 10, 15, 20 or 25 mm. All 11 recordings with local 3D labels use 15 mm at A = 0°. Within each recording we maximize d and d̂ separately over the same valid vertex–frame pairs. Teacher peaks range from 9.68 to 11.58 model mm with a median of 11.10, or 63.4% of the radius. Under whole-recording holdout, predicted peaks on this support range from 10.73 to 12.06 model mm.

**Table 6.**  Peak amplitude and differences at a fixed location and time for the same 11 recordings, in model mm.

| Held out | Median predicted peak | Mean absolute peak difference | Normal at teacher peak | 3D at teacher peak |
| --- | ---: | ---: | ---: | ---: |
| Recording | 11.142 | 0.466 | 0.704 | 0.882 |
| Station | 10.995 | 0.612 | 0.875 | 1.063 |
| Azimuth A | 12.065 | 0.902 | 1.230 | 2.535 |

The peak difference compares separate maxima. The last two columns fix both frame and vertex at the teacher maximum and report the absolute normal difference and the Euclidean 3D difference. The last three columns give equally weighted means over recordings.

Similar peaks may occur at different material points. Under whole-recording holdout, fixing the location and time at the teacher maximum increases the mean absolute inward difference from 0.466 to 0.704. We further stratified all valid pairs by the teacher value of ρ. The boundaries were chosen for descriptive analysis and played no role in training or recording selection.

**Table 7.**  Differences between endoscopic predictions and the local teacher by inward displacement, in model mm.

| Relative motion | Pairs | Frames | Recording 3D | Station 3D | Azimuth 3D | Recording normal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ρ < 0.2 | 733,327 | 1,625 | 0.288 | 0.328 | 0.683 | 0.171 |
| 0.2 ≤ ρ < 0.5 | 80,318 | 1,044 | 0.540 | 0.683 | 1.682 | 0.368 |
| ρ ≥ 0.5 | 2,438 | 384 | 0.673 | 0.810 | 2.199 | 0.519 |
| All | 816,083 | 1,625 | 0.314 | 0.365 | 0.786 | 0.191 |

Each vertex–frame pair contributes to one band. Outward motion is included in the first band. A frame may contribute to several bands. The 3D columns report mean Euclidean displacement differences. The normal column reports the mean absolute inward difference.

All 11 recordings contain local inward motion of at least half the radius. This accounts for 2,438 pairs (0.30% of valid pairs) distributed across 384 frames (23.6% of dynamic time points). Recording peaks describe the observed amplitude, whereas the pooled average mostly reflects more frequent small motions. We lack comparable local 3D labels at 20 and 25 mm of actuator travel and cannot infer the accuracy of surface motion at those settings from this table.

### 5.4  Contributions of supervision and model architecture

Using the previous shared model and fixed recording splits, we removed one group of loss terms at a time and retrained. We evaluated each comparison on the same valid observations. We report these ablations separately to avoid confounding the effects of fine-tuning and network architecture.

**Table 8.**  Supervision ablations for the previous shared model. Values are means and sample standard deviations over three initializations. Lengths are in model mm.

| Removed term | Metric | Full | After removal |
| --- | ---: | ---: | ---: |
| Local cylinder 3D | Local 3D | 0.315 ± 0.002 | 0.787 ± 0.011 |
| Direct side-view loss | Lower edge (px) | 0.399 ± 0.007 | 2.934 ± 0.009 |
| Shaft constraints | Shaft distance | 2.986 ± 0.072 | 7.772 ± 0.190 |

Each of the three ablations worsened its corresponding metric for all three initializations. With one fixed initialization, removing marker supervision from the hemisphere loading group increased 3D marker error from 0.352 to 0.614, while side-view edge error fell from 1.238 to 1.011 px. A closer fit to the side-view contour need not improve the estimate of 3D motion.

**Table 9.**  Architectural comparisons using the previous model family. Values are means over three initializations under the whole-recording holdout protocol.

| Architecture | Angle (°) | Local 3D | 3D marker | Side (px) | Shaft distance |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared network | 1.601 | 0.315 | 0.354 | 1.231 | 2.986 |
| No orientation normalization | 2.505 | 0.309 | 0.400 | 1.405 | 7.205 |
| Routed pair of experts | 1.570 | 0.308 | 0.351 | 1.233 | 3.890 |
| Residual network | 1.591 | 0.304 | 0.363 | 1.247 | 3.197 |
| Radial convolution | 1.869 | 0.317 | 0.357 | 1.185 | 2.999 |
| Unweighted heterogeneous ensemble | 1.500 | 0.304 | 0.351 | 1.182 | 2.876 |
| Routed heterogeneous ensemble | 1.509 | 0.304 | 0.351 | 1.180 | 2.841 |

We trained the two experts separately and froze them before fitting the router. The two-expert model had lower local error on the cylinder but a larger offset from the shaft axis. The heterogeneous ensemble comprised a shared network, a residual network, and a radial convolutional network. For the first initialization, paired bootstrap intervals for the differences between equal weighting and routing included zero for all five metrics, covering local 3D error, lower-edge error, angular error, 3D marker error, and side-view edge error.

Compared with the previous shared model initialized with the same random seed, the main model reduced the mean side-view contour error by 0.071 px. The paired 95% interval for the difference was [−0.114, −0.017] px. The interval for the difference in 3D marker error was [−0.0279, 0.0035] model mm. Changes in training stages and constraints preclude attributing these differences solely to initial loading memory.

The purely optical method identified peaks from the dark-region boundary and intensity differences along 72 directions. At 471 prespecified hold midpoints, we first averaged within recordings and then weighted the 427 nonzero-travel recordings equally, obtaining an angular error of 9.438°. At the same time points, the previous shared network and the two-expert model yielded 1.594° and 1.606°, respectively. This comparison evaluates directional localization alone.

## 6  Discussion

### 6.1  Material correspondence and the evaluation reference frame

The same endoscopic outputs can receive different scores under different evaluation references. In the hemisphere loading group, the original 30,279 point–frame pairs yielded an error of 0.368. Restricting the comparison to 21,650 common pairs that passed the pose checks, while retaining the original reference frame, yielded 0.359. Applying the correction in Eq. (6) to these same pairs reduced the error to 0.345. The first change arose from screening and the second from a coordinate transformation. The network weights remained unchanged throughout.

Table 5 shows that the discrepancy between endoscopic predictions and teacher estimates alone can miss shared biases. Errors in template binding, temporal pairing, or mounting may affect both the teacher and the endoscopic model, leaving them in close agreement. Held-out stereo points provide an additional check on material trajectories, although triangulation and camera calibration also affect these observations. In a separate check of soft supervision for bending, the endoscopic predictions differed from the bending teacher used for training by 0.447 model mm over 506,438 valid vertex–frame pairs. This region excludes the principal loading direction and differs from the region covered by the leave-one-marker-out reconstruction.

The residual of the endoscopic prediction relative to the observation equals the sum of its residual relative to the teacher and the teacher residual relative to the observation. The two vectors can reinforce or cancel each other, so their mean magnitudes are not additive. For the held-out cylinder points, the mean teacher–stereo difference of 0.726 and the mean endoscope–teacher difference of 0.147 alone bound the mean endoscope–stereo difference between 0.579 and 0.873 by the triangle inequality. Even exact reproduction of the current teacher would carry its bias into the predictions for this group.

### 6.2  Implications for soft sensing and manipulation

Preserving material identifiers across frames places local inward motion, cross-sectional deflection, and recovery after release on a common timeline. In a compliant gripper finger equipped with an internal camera, such trajectories could provide feedback on relative motion between the finger pad and tip during grasping. In tactile interfaces, they could help distinguish the location of a press from the direction of bending. Task-specific experiments are needed to establish the benefits for closed-loop control and gesture recognition.

The studies reused recordings from the same platform, and some mounting calibrations were shared across recordings. Grouped evaluation characterizes the developed system on held-out actions. Independent validation on new devices remains an open question.

The current evidence comes from segmented actions with a single indenter. The main experiments did not test automatic selection of an unloaded reference during continuous operation, adaptation to remounting, or separation of simultaneous contacts. The white-glove recording served only for replay of unconstrained hand gestures. The deepest point marks the peak inward normal displacement of the mesh. It cannot be converted directly into indenter travel, contact force, or the actual center of contact.

## 7  Conclusion

A single internal camera can estimate local pad indentation and tip deflection together on an unsupported soft finger. The model predicts 3D displacements for 3,649 material vertices. The local teacher peak exceeded half the unloaded radius in each of the 11 cylinder recordings. The mean absolute difference between predicted and teacher peaks was 0.466 model mm when entire recordings were held out. Stereo markers supplied motion information poorly constrained by one silhouette. Withheld markers showed that a model can reproduce a teacher’s bias. Accuracy statements apply only to the regions where observations are available.

### Data availability and scope of verification

The main results correspond to the archived GS162 version. The architectural and loss comparisons use the GS145 model family. The accompanying materials include fold assignments, statistics by point and recording, representative replays, and an example that recomputes displacements from pre-extracted endoscopic features. Code, weights, statistical supplements, and demonstrations are available in the GitHub repository googo2025/VTouch-Large-Deformation and its v1.0.0 release. The demonstration package excludes the full raw recordings.

## References

[^1]: Daniel Fernandes Gomes, Zhonglin Lin and Shan Luo. [GelTip: A Finger-shaped Optical Tactile Sensor for Robotic Manipulation](https://arxiv.org/pdf/2008.05404). arXiv:2008.05404 (2020), p. 5.

[^2]: Guanlan Zhang et al. [DelTact: A Vision-based Tactile Sensor Using Dense Color Pattern](https://arxiv.org/pdf/2202.02179). arXiv:2202.02179 (2022), p. 6.

[^3]: Won Kyung Do, Bianca Jurewicz, and Monroe Kennedy III. [DenseTact 2.0: Optical Tactile Sensor for Shape and Force Reconstruction](https://arxiv.org/abs/2209.10122). arXiv:2209.10122 (2023), abstract.

[^4]: Ruoyu Wang et al. [Real-time Soft Body 3D Proprioception via Deep Vision-based Sensing](https://arxiv.org/pdf/1904.03820). arXiv:1904.03820 (2019), secs. III–IV.

[^5]: Ning Guo et al. [Reconstructing Soft Robotic Touch via In-Finger Vision](https://doi.org/10.1002/aisy.202400022). Advanced Intelligent Systems 6 (2024), 2400022.

[^6]: Ruohan Zhang et al. [PneuGelSight: Soft Robotic Vision-Based Proprioception and Tactile Sensing](https://doi.org/10.1177/02783649251378153). The International Journal of Robotics Research, doi 10.1177/02783649251378153.

[^7]: OMNIVISION. [OV9734 image sensor](https://www.ovt.com/products/ov9734/). Module and lens details follow the selected hardware configuration. [N735 module listing](https://item.taobao.com/item.htm?id=779858504387), item 779858504387.

[^8]: Bernhard Kerbl et al. [3D Gaussian Splatting for Real-Time Radiance Field Rendering](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/). ACM Transactions on Graphics 42, no. 4 (2023), sec. 6.

[^9]: Till Kroeger et al. [Fast Optical Flow using Dense Inverse Search](https://arxiv.org/abs/1603.03590). arXiv:1603.03590 (2016), sec. 3.
