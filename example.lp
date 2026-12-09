#!/usr/bin/env clingo
% A broad sample of the clingo 6 input language.

%* block comments
   %* can be nested *%
*%

%*! edge(X, Y)
Holds if there is an edge from `X` to `Y`.

Args:
- X: the source node
- Y: the target node
*%
edge(1,2). edge(2,0x1F). edge(0o17,0b101). edge(1'000,1'000'000).

#const n = 10. [default]
#const m = n*2. [override]

#program base.
#program step(t).
#parts base, step(1).

#include "other.lp".
#include <incmode>.

#defined p/1.
#show reach/2.
#show -q/1.
#show X : reach(X,_).
#show.
#project p/1.
#project p(X) : q(X).
#heuristic p(X) : q(X). [1@2, sign]
#edge (a,b) : edge(a,b).
#external e(X) : node(X). [false]
#external f. [release]

node(X) :- edge(X,_).
node(Y) :- edge(_,Y).
reach(X,Y) :- edge(X,Y).
reach(X,Z) :- reach(X,Y), edge(Y,Z), not blocked(Y), not not open(Y).
-q(X) :- node(X), X != 3, X >= 1, X < n, X = Y**2 + |Z| \ 3, Y = -Z, Z = 1..3.
a'; b' | c :- X' = 1, a''(X').
1 { color(X,C) : col(C) } 1 :- node(X).

label(X, "node \"\u{48}\" \n") :- node(X).
label(X, f"node {X:>3} has {Y}, {{escaped}} {X!r} {Y:0>8b} {T.a} {T[0]}") :- node(X), deg(X,Y), t(T).

ok :- #count { X : node(X) } > 2.
ok :- #sum { W,X : weight(X,W) } = S, #sum+ { W : weight(_,W) } < S.
ok :- M = #min { X : node(X) }, N = #max { X : node(X); #inf }.
ok :- L = #sort { X : node(X) }, L = (1,2).
ok :- X = #sup, Y = #infimum, #true, not #false.
ok :- X = @external(1,2).

:~ node(X), cost(X,C). [C@1, X]
:- not ok.

#minimize { C,X : cost(X,C) }.
#maximize { 1@2,X : node(X) }.

#theory diff {
    term {
        + : 1, binary, left;
        - : 2, unary
    };
    &diff/0 : term, { <=, >=, = }, term, any;
    &dom/1 : term, head
}.

&diff { x - y } <= 3 :- node(x).
:- &dom(1) { 1..3 } = x, X&Y = 1.

#script (python)
import clingo

def external(a, b):
    return clingo.Number(a.number + b.number)
#end.

#script (lua)
function main(prg)
    prg:ground({{"base", {}}})
end
#end.
