import math

def run(f, method, eps=0.0001, budget=None, a=-2.0, b=2.0):
    cache = {}

    def ev(x):
        if x not in cache:
            cache[x] = f(x)
        return cache[x]
    ev(a)
    ev(b)
    history = []
    limit = budget - 1 if budget else 10 ** 9
    reason = 'точность'

    def enough(points):
        return len(cache) + len(set(points) - cache.keys()) <= limit

    def record(c, d, fc, fd, old_a, old_b, kind='сравнение'):
        history.append(dict(a=old_a, b=old_b, c=c, d=d, fc=fc, fd=fd, left=fc <= fd, new_a=a, new_b=b, kind=kind))
    if method == 'сетка':
        intervals = math.ceil((b - a) / eps) if budget is None else budget - 2
        nodes = intervals + 1
        if budget is None and nodes + 1 > 100000:
            return dict(method=method, reason='превышен лимит', nodes=nodes, nf=0, L=None, x=None, fx=None, history=[])
        xs = [a + (b - a) * i / intervals for i in range(nodes)]
        vals = [ev(x) for x in xs]
        i = min(range(nodes), key=lambda j: vals[j])
        old_a, old_b = (a, b)
        a, b = (xs[max(0, i - 1)], xs[min(nodes - 1, i + 1)])
        history.append(dict(a=old_a, b=old_b, points=xs, values=vals, new_a=a, new_b=b, kind='сетка'))
        reason = 'точность' if b - a <= 2 * eps * (1 + 1e-10) else 'бюджет'
    elif method == 'дихотомия':
        delta = eps / 4
        while b - a > 2 * eps:
            c = (a + b) / 2 - delta
            d = (a + b) / 2 + delta
            if not a < c < d < b:
                reason = 'округление'
                break
            if not enough([c, d]):
                reason = 'бюджет'
                break
            fc, fd = (ev(c), ev(d))
            old_a, old_b = (a, b)
            old_c, old_d = (c, d)
            if fc <= fd:
                b = d
            else:
                a = c
            record(c, d, fc, fd, old_a, old_b)
    elif method == 'золотое':
        tau = (math.sqrt(5) - 1) / 2
        c = b - tau * (b - a)
        d = a + tau * (b - a)
        while b - a > 2 * eps:
            if not a < c < d < b:
                reason = 'округление'
                break
            if not enough([c, d]):
                reason = 'бюджет'
                break
            fc, fd = (ev(c), ev(d))
            old_a, old_b = (a, b)
            old_c, old_d = (c, d)
            if fc <= fd:
                b = d
                d = c
                c = b - tau * (b - a)
            else:
                a = c
                c = d
                d = a + tau * (b - a)
            record(old_c, old_d, fc, fd, old_a, old_b)
    elif method == 'фибоначчи':
        fib = [0, 1]
        if budget:
            n = max(3, budget - 1)
            while len(fib) <= n:
                fib.append(fib[-1] + fib[-2])
        else:
            while fib[-1] < (b - a) / eps * 1:
                fib.append(fib[-1] + fib[-2])
            n = len(fib) - 1
        c = a + fib[n - 2] / fib[n] * (b - a)
        d = a + fib[n - 1] / fib[n] * (b - a)
        for m in range(n, 2, -1):
            if b - a <= 2 * eps:
                break
            if m == 3:
                c = (a + b) / 2
                d = math.nextafter(c, b)
            if not a < c < d < b:
                reason = 'округление'
                break
            if not enough([c, d]):
                reason = 'бюджет'
                break
            fc, fd = (ev(c), ev(d))
            oa, ob = (a, b)
            oc, od = (c, d)
            if fc <= fd:
                b = d
                d = c
                if m > 3:
                    c = a + fib[m - 3] / fib[m - 1] * (b - a)
            else:
                a = c
                c = d
                if m > 3:
                    d = a + fib[m - 2] / fib[m - 1] * (b - a)
            record(oc, od, fc, fd, oa, ob, 'последний' if m == 3 else 'Фибоначчи')
        else:
            reason = 'точность' if b - a <= 2 * eps else 'бюджет' if budget else 'округление'
        if b - a > 2 * eps and reason == 'точность':
            reason = 'бюджет' if budget else 'округление'
    elif method == 'Брент':
        x = w = v = a + (b - a) / 2
        fx = fw = fv = ev(x)
        previous = b - a
        for _ in range(2000):
            if b - a <= 2 * eps:
                break
            midpoint = (a + b) / 2
            step = None
            if len({x, w, v}) == 3:
                numerator = (x - w) ** 2 * (fx - fv) - (x - v) ** 2 * (fx - fw)
                denominator = 2 * ((x - w) * (fx - fv) - (x - v) * (fx - fw))
                if denominator:
                    u = x - numerator / denominator
                    curvature = ((fv - fx) / (v - x) - (fw - fx) / (w - x)) / (v - w)
                    if curvature > 0 and a + eps / 8 < u < b - eps / 8 and (eps / 8 < abs(u - x) < previous / 2):
                        step = u - x
            kind = 'парабола' if step is not None else 'золотое'
            if step is None:
                step = (3 - math.sqrt(5)) / 2 * (b - x if x < midpoint else a - x)
            tolerance = max(eps / 16, math.ulp(x) * 4)
            if abs(step) < tolerance:
                step = math.copysign(tolerance, step)
            u = x + step
            if not a < u < b or u == x:
                reason = 'округление'
                break
            if not enough([u]):
                reason = 'бюджет'
                break
            fu = ev(u)
            oa, ob = (a, b)
            old_x, old_fx = (x, fx)
            if fu <= fx:
                if u < x:
                    b = x
                else:
                    a = x
                v, fv = (w, fw)
                w, fw = (x, fx)
                x, fx = (u, fu)
            else:
                if u < x:
                    a = u
                else:
                    b = u
                if fu <= fw or w == x:
                    v, fv = (w, fw)
                    w, fw = (u, fu)
                elif fu <= fv or v == x or v == w:
                    v, fv = (u, fu)
            previous = abs(step)
            history.append(dict(a=oa, b=ob, c=u, d=old_x, fc=fu, fd=old_fx, new_a=a, new_b=b, kind=kind))
        else:
            reason = 'лимит итераций'
    x = (a + b) / 2
    fx = ev(x)
    if budget:
        assert len(cache) <= budget
    return dict(method=method, reason=reason, nf=len(cache), L=b - a, x=x, fx=fx, a=a, b=b, it=len(history), history=history)

FUNCTIONS = {'f1': lambda x: x, 'f2': lambda x: -x, 'f3': lambda x: (x - 0.37) ** 2, 'f4': lambda x: abs(x - 0.37), 'f5': lambda x: (x - 0.37) ** 4, 'f6': lambda x: max(abs(x - 0.37) - 0.4, 0) ** 2, 'f0': lambda x: 1.0, 'граница': lambda x: (x - 2) ** 2, 'g': lambda x: min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)}
MINIMA = {'f1': (-2, -2, -2), 'f2': (2, 2, -2), 'f3': (0.37, 0.37, 0), 'f4': (0.37, 0.37, 0), 'f5': (0.37, 0.37, 0), 'f6': (-0.03, 0.77, 0), 'f0': (-2, 2, 1), 'граница': (2, 2, 0), 'g': (1.2, 1.2, 0)}

def calculate(name, method, eps=1e-4, budget=None, a=-2., b=2.):
    result = run(FUNCTIONS[name],method,eps,budget,a,b)
    if result['x'] is not None:
        left,right,minimum = MINIMA[name]
        x = result['x']
        result['Ex'] = max(left-x,x-right,0)
        result['Ef'] = FUNCTIONS[name](x)-minimum
    return result

def show(name, method, result):
    if result['x'] is None:
        print(name,method,result['nodes'],'узлов',result['reason'],sep=' | ')
    else:
        print(name,method,result['nf'],result['L'],result['x'],
              result['Ex'],result['Ef'],result['reason'],sep=' | ')

methods = ['сетка','дихотомия','золотое','фибоначчи']
 
shrink = {}
print('Метод | k | L_k | L_(k+1)/L_k')
for method in methods[1:]:
    result = calculate('f3',method)
    lengths = [4.] + [step['new_b']-step['new_a'] for step in result['history']]
    shrink[method] = lengths
    for k in range(len(lengths)-1):
        print(method,k,lengths[k],lengths[k+1]/lengths[k],sep=' | ')

 
accuracy = []
print('f | Метод | N_f | L | x | E_x | E_f | Остановка')
for name in ['f1','f2','f3','f4','f5','f6','f0','граница']:
    tolerances = [1e-4] if name in ['f0','граница'] else [1e-2,1e-4,1e-6]
    for eps in tolerances:
        print('Точность:',eps)
        for method in methods:
            result = calculate(name,method,eps)
            show(name,method,result)
            accuracy.append((name,method,eps,result))

 
budgets = []
print('f | Метод | N_f | L | x | E_x | E_f | Остановка')
for name in ['f3','f6']:
    for budget in [10,20,40]:
        print('Бюджет:',budget)
        for method in methods:
            result = calculate(name,method,eps=1e-12,budget=budget)
            show(name,method,result)
            budgets.append((name,method,budget,result))

 
nonunimodal = []
for a,b in [(-2.,2.),(.5,2.)]:
    print('Исходный интервал:',a,b)
    print('f | Метод | N_f | L | x | E_x | E_f | Остановка')
    for method in methods:
        result = calculate('g',method,a=a,b=b)
        show('g',method,result)
        nonunimodal.append((method,a,b,result))
        if method != 'сетка':
            print('k | a | b | c | d | f(c) | f(d) | a после | b после')
            first_lost = None
            for k,step in enumerate(result['history'],1):
                print(k,*[step[key] for key in ['a','b','c','d','fc','fd','new_a','new_b']],sep=' | ')
                if first_lost is None and not step['new_a'] <= 1.2 <= step['new_b']:
                    first_lost = k
            print('Первый шаг исключения глобального минимума:',first_lost)
 
scaled_results = []
print('f | A | B | N_f | a | b | x | E_x | E_f исходной | Первое иное сравнение')
for name in ['f3','f5']:
    reference = run(FUNCTIONS[name],'золотое',eps=1e-6)
    for A in [1e-12,1,1e12]:
        for B in [0,1e16]:
            def scaled(x):
                return A*FUNCTIONS[name](x)+B
            result = run(scaled,'золотое',eps=1e-6)
            changed = None
            for k,(old,new) in enumerate(zip(reference['history'],result['history']),1):
                if old['left'] != new['left']:
                    changed = k
                    break
            result['Ex'] = abs(result['x']-.37)
            result['Ef'] = FUNCTIONS[name](result['x'])
            print(name,A,B,result['nf'],result['a'],result['b'],result['x'],
                  result['Ex'],result['Ef'],changed,sep=' | ')
            scaled_results.append((name,A,B,result))
 
brent_results = []
print('f | Метод | N_f | L | x | E_x | E_f | Остановка')
for name in ['f3','f4','f5']:
    for eps in [1e-4,1e-6]:
        print('Точность:',eps)
        for method in ['золотое','Брент']:
            result = calculate(name,method,eps)
            show(name,method,result)
            brent_results.append((name,method,eps,result))
