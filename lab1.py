from timeit import timeit

def count_naive(a, b, c):
    cou = 0
    if 1 % b == c:
        cou += 1
    for y in range(1, b):
        u = 0
        number = 1
        while u != y:
            number = number * a
            u += 1
        if number % b == c:
            cou += 1
    return cou

def count_fastpow(a, b, c):
    cou = 0
    for y in range(b):
        if pow(a, y, b) == c:
            cou += 1
    return cou

def count_iter(a, b, c):
    cou = 0
    r = 1 % b
    for y in range(b):
        if r == c:
            cou += 1
        r = r * a % b
    return cou

def neighbors(a, b, c):
    points = [((a - 1) % b, b, c), ((a + 1) % b, b, c), (a, b, (c - 1) % b), (a, b, (c + 1) % b)]
    if b - 1 >= 2:
        points.append((a % (b - 1), b - 1, c % (b - 1)))
    points.append((a % (b + 1), b + 1, c % (b + 1)))
    return points

def selected_powers(b):
    k = 500
    return {i * (b - 1) // (k - 1) for i in range(k)}

def count_sp_naive(a, b, c):
    cou = 0
    for y in selected_powers(b):
        r = 1
        for j in range(y):
            r = r * a % b
        if r == c:
            cou += 1
    return cou

def count_sp_fastpow(a, b, c):
    cou = 0
    for y in selected_powers(b):
        if pow(a, y, b) == c:
            cou += 1
    return cou

def count_sp_iter(a, b, c):
    selected = selected_powers(b)
    cou = 0
    r = 1 % b
    for y in range(b):
        if y in selected and r == c:
            cou += 1
        r = r * a % b
    return cou


# func выбирает полную или разреженную модель. Формула одна и та же.
def s(a,b,c,a1,b1,c1,func=count_iter):
    old = func(a,b,c)
    new = func(a1,b1,c1)
    chisl = abs(new-old)/max(old,1)
    znam = max(abs(a1-a)/max(a,1),abs(b1-b)/b,abs(c1-c)/max(c,1))
    if znam == 0:
        return 0
    return chisl/znam

def klab(a,b,c,func=count_iter):
    values = []
    for a1,b1,c1 in neighbors(a,b,c):
        values.append(s(a,b,c,a1,b1,c1,func))
    return max(values)

# Замеры полного диапазона.
print('b | naive, с | fastpow, с | iter, с')
times = []
for b in [100,300,1000,3000,10000]:
    row = [b]
    for func in [count_naive,count_fastpow,count_iter]:
        runs = 2 if func is count_naive and b > 300 else 30
        row.append(timeit(lambda: func(2,b,1),number=runs)/runs)
    print(*row,sep=' | ')
    times.append(row)

# Все возмущения в одной таблице.
print('a | b | c | N | a-1 | a+1 | c-1 | c+1 | b-1 | b+1')
for a in [2,3,5]:
    for b in [7,11,13,17]:
        for c in range(b):
            answers = [count_iter(*point) for point in neighbors(a,b,c)]
            print(a,b,c,count_iter(a,b,c),*answers,sep=' | ')

 
print('p | N | klab')
points = [(2,7,c) for c in range(7)] + [(2,11,c) for c in range(3)]
for a,b,c in points:
    print((a,b,c),count_iter(a,b,c),klab(a,b,c),sep=' | ')
 
print('p | p1 | N | N1 | D | S | Строгая')
for a,b,c in [(2,7,3),(3,11,0),(5,13,4)]:
    c1 = (c+1)%b
    d = abs(c1-c)/max(c,1)
    print((a,b,c),(a,b,c1),count_iter(a,b,c),count_iter(a,b,c1),
          d,s(a,b,c,a,b,c1),'+∞',sep=' | ')
 
distribution = {}
shares = []
maximum = -1
best_points = []
stable = None
for b in range(2,51):
    changed = 0
    for a in range(b):
        for c in range(b):
            count = count_iter(a,b,c)
            distribution[count] = distribution.get(count,0)+1
            value = klab(a,b,c)
            if value > 0:
                changed += 1
            if value > maximum:
                maximum = value
                best_points = [(a,b,c)]
            elif value == maximum:
                best_points.append((a,b,c))
            if value == 0 and b > 2 and stable is None:
                stable = (a,b,c)
    shares.append((b,changed/(b*b)))

print('Условие | Количество')
print('Все точки |',sum(distribution.values()))
print('N = 0 |',distribution.get(0,0))
print('N = 1 |',distribution.get(1,0))
print('N >= 2 |',sum(count for n,count in distribution.items() if n >= 2))
print('Максимум klab |',maximum)
print('Точки с максимумом |',best_points)
print('Устойчивая точка |',stable)
print('p1 | N(p1) | S')
for point in neighbors(*stable):
    print(point,count_iter(*point),s(*stable,*point),sep=' | ')
 
print('a | b | c | naive | fastpow | iter')
for b in [1000,10000,100000]:
    for a,c in [(2,1),(0,0),(3,2)]:
        answers = [func(a,b,c) for func in [count_sp_naive,count_sp_fastpow,count_sp_iter]]
        assert answers[0] == answers[1] == answers[2]
        print(a,b,c,*answers,sep=' | ')

 
print('b | naive, с | fastpow, с | iter, с')
previous = {}
for b in [10**3,10**5,10**7,10**9,10**12,10**15]:
    row = [b]
    for func in [count_sp_naive,count_sp_fastpow,count_sp_iter]:
        prediction = None
        if func in previous:
            b0,t0 = previous[func]
            if func is count_sp_naive:
                prediction = t0*sum(selected_powers(b))/sum(selected_powers(b0))
            elif func is count_sp_iter:
                prediction = t0*b/b0
        if prediction is not None and prediction > 60:
            row.append(f'Не выполнять, прогноз {prediction:.6g} с')
        else:
            runs = 100 if func is count_sp_fastpow else 1
            seconds = timeit(lambda: func(2,b,1),number=runs)/runs
            previous[func] = (b,seconds)
            row.append(seconds)
    print(*row,sep=' | ')

 
print('b | Изменение | N | N1 | S')
labels = ['a-1','a+1','c-1','c+1','b-1','b+1']
maxima = []
for b in [10**6,10**9,10**12]:
    for label,point in zip(labels,neighbors(2,b,1)):
        print(b,label,count_sp_fastpow(2,b,1),count_sp_fastpow(*point),
              s(2,b,1,*point,func=count_sp_fastpow),sep=' | ')
    maxima.append((b,klab(2,b,1,count_sp_fastpow)))
print('b | klab')
for b,value in maxima:
    print(b,value,sep=' | ')

print('a | b | c | N_sp')
for a in [1,2]:
    print(a,10**12,1,count_sp_fastpow(a,10**12,1),sep=' | ')





# старое
#print(count_naive(5,99,1))
#print(count_fastpow(5,99,1))
#print(count_iter(5,99,1))

#   \(a\) — число, которое возводим в степень;
#   \(y\) — показатель степени, который подбираем;
#   \(b\) — делитель;
#  \(c\) — нужный остаток.
 
