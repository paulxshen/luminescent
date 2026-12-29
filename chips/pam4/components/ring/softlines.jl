# hard and soft mesh lines of a run, from the solver's own makemesh (no simulation; writes into the folder: use a copy without fields): julia softlines.jl <run copy> softlines.json
ENV["JULIA_PKG_PRECOMPILE_AUTO"] = 0
root = normpath(joinpath(@__DIR__, "..", "..", "..", "..", ".."))
include(joinpath(root, "src", "main.jl"))
const LOG = []
src = read(joinpath(root, "src", "core", "mesh.jl"), String)
hook = "        sort!(lines)\n\n        # 6. cells"
@assert count(hook, src) == 1
src = replace(src, hook => "        sort!(lines)\n        push!(LOG, (; dim, hard=copy(hard), soft=[(s.y, s.n) for s = soft], lines=copy(lines)))\n\n        # 6. cells")
src = replace(src, "function makemesh(" => "function _makemesh(")
include_string(Main, src)
function makemesh(mvs, bbox, nres; pml=nothing, kw...)
    empty!(LOG)
    r = _makemesh(mvs, bbox, nres; pml, kw...)
    if !isnothing(pml)  # the FDTD grid: save and stop
        nums(v) = "[" * join(Float64.(v), ",") * "]"
        axis(l) = "{\"dim\":$(l.dim),\"hard\":$(nums(l.hard)),\"soft\":$(nums(first.(l.soft))),\"n\":$(nums(last.(l.soft))),\"lines\":$(nums(l.lines))}"
        write(ARGS[2], "{\"log\":[" * join(axis.(LOG), ",") * "],\"rulers\":[" * join(nums.(r), ",") * "]}")
        exit(0)
    end
    r
end
picrun(ARGS[1]; setup_only=true)
