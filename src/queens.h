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

    void clearScreen();
    void printBoard(bool finalResult = false);
    // void getColorRGB(char region, unsigned char& r, unsigned char& g, unsigned char& b);
    bool isValid();
    bool nextCombination();

public:
    QueensSolver();
    bool loadFile(string filename);
    void solve();
    // void saveSolutionImage(string filename);
};

#endif 