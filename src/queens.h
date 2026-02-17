#ifndef QUEENS_H
#define QUEENS_H

#include <vector>
#include <string>
#include <chrono>

using namespace std;

class QueensSolver {
private:
    int N;
    vector<string> colorMap;
    vector<int> queen;
    long long iterations;
    long long searchDuration;
    bool solutionFound;

    void clearScreen();
    void printBoard(bool finalResult = false);
    bool isValid();
    bool nextCombination();

public:
    QueensSolver();
    bool loadFile(string filename);
    void solve();
    void saveSolution(string filename);
};

#endif 