// Test runner: reads one test case from stdin, calls the student's function,
// prints the result with the printPath from the assignment spec.
// Built against the student's Algo.h/.cpp and PathNode.h/.cpp (not main.cpp).
#include <iostream>
#include <string>

#include "Algo.h"

using namespace std;

void printPath(PathNode* head, bool showProb = false) {
    cout << "Solution Path:\n";
    while (head != nullptr) {
        cout << "Node: " << head->name
             << " | f: " << head->f
             << " | g: " << head->g
             << " | h: " << head->h;
        if (showProb) {
            cout << " | pSafe: " << head->pSafe;
        }
        cout << "\n";
        head = head->next;
    }
}

static double W[100][100];
static double R[100][100];
static int C3[100][3];
static int C2[100][2];
static int G[100][100];

int main() {
    int task;
    cin >> task;
    if (task == 1) {
        int s, g, n;
        cin >> s >> g >> n;
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j) cin >> W[i][j];
        printPath(findMeshPath(W, s, g));
    } else if (task == 2) {
        int s, g, mode, n;
        cin >> s >> g >> mode >> n;
        for (int i = 0; i < n; ++i) cin >> C3[i][0] >> C3[i][1] >> C3[i][2];
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j) cin >> W[i][j];
        printPath(findAUVPath(W, C3, s, g, mode));
    } else if (task == 3) {
        int s, g, mode, n;
        double lambda;
        cin >> s >> g >> lambda >> mode >> n;
        for (int i = 0; i < n; ++i) cin >> C2[i][0] >> C2[i][1];
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j) cin >> W[i][j];
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j) cin >> R[i][j];
        printPath(findProbabilisticPath(W, R, C2, s, g, lambda, mode), true);
    } else if (task == 4) {
        int m, n, sx, sy, gx, gy, mode;
        cin >> m >> n >> sx >> sy >> gx >> gy >> mode;
        for (int r = 0; r < m; ++r)
            for (int c = 0; c < n; ++c) cin >> G[r][c];
        printPath(findGamePath(G, m, n, sx, sy, gx, gy, mode));
    } else if (task == 5) {
        int m, n, sx, sy, ex, ey, mode;
        cin >> m >> n >> sx >> sy >> ex >> ey >> mode;
        for (int r = 0; r < m; ++r)
            for (int c = 0; c < n; ++c) cin >> G[r][c];
        printPath(findPCBPath(G, m, n, sx, sy, ex, ey, W, mode));
    }
    return 0;
}
