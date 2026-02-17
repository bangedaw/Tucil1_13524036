#include "queens.h"
#include <iostream>
#include <fstream>
#include <string>
#include <thread>
#include <cmath>
#include <cstdlib>
#include <set>

#ifdef _WIN32
#include <windows.h>
#else
#include <unistd.h>
#endif

using namespace std::chrono;

QueensSolver::QueensSolver(){
    iterations = 0;
    searchDuration = 0;
    solutionFound = false;
}

void QueensSolver::clearScreen() {
    #ifdef _WIN32
        system("cls");
    #else
        system("clear");
    #endif    
}

void QueensSolver::printBoard(bool finalResult){
    if(!finalResult){
        cout << "FRAME_START" << endl;
        cout << "Iteration: " << iterations << endl;
    }

    for (int i=0 ; i<N ; i++){
        for (int j=0 ; j<N ; j++){
            if (queen[i]== j){
                cout << "#";
            } else {
                cout << colorMap[i][j];
            }
        }
        cout << endl;
    }

    if(!finalResult){
        cout << "FRAME_END" << endl;
    }

    // if(!finalResult){
    //     this_thread::sleep_for(milliseconds(10));
    // }
}

bool QueensSolver::isValid(){
    for(int i=0 ; i<N ; i++){
        for(int j=i+1 ; j<N ; j++){
            if(queen[i] == queen[j]) return false;
        }
    }

    for(int i=0 ; i<N ; i++){
        char colorI = colorMap[i][queen[i]];

        for(int j=i+1 ; j<N ; j++){
            char colorJ = colorMap[j][queen[j]];
            if(colorI == colorJ) return false;
        }
    }

    for(int i=0 ; i<N ; i++){
        for(int j=i+1 ; j<N ; j++){
            int rowDiff = abs(i-j);
            int colDiff = abs(queen[i] - queen[j]);

            if(rowDiff <= 1 && colDiff <= 1) return false;
        }
    }

    return true;
}

bool QueensSolver::nextCombination(){
    int row = N-1;
    while(row >= 0){
        queen[row]++;

        if(queen[row] < N){
            return true;
        }else{
            queen[row] = 0;
            row--;
        }
    }
    return false;
}

bool QueensSolver::loadFile(string filename){
    ifstream file(filename);
    if(!file.is_open()){
        cout << "Failed to open file!" << endl;
        return false;
    }

    colorMap.clear();

    string line;
    while(file >> line){
        colorMap.push_back(line);
    }
    file.close();

    if(colorMap.empty()) return false;
    N = colorMap.size();

    queen.resize(N, 0);
    set<char> uniqueColors;
    
    for(const auto& s : colorMap){
        if(s.length() != N){
            cout << "Invalid input!" << endl;
            return false;
        }

        for(char c : s){
            uniqueColors.insert(c);
        }
    }

    if(uniqueColors.size() != N){
        cout << "Invalid input! Number of colors (" << uniqueColors.size() << ") does not match board dimension (" << N << ")." << endl;
        return false;
    }

    return true;
}

void QueensSolver::solve(){
    cout << "Start a search for a board " << N << "x" << N << "..." << endl;

    this_thread::sleep_for(seconds(1));
    auto start = high_resolution_clock::now();
    solutionFound = false;

    do{
        iterations++;

        if(iterations % (N < 6 ? 10 : (N < 8 ? 10000 : (N < 11 ? 10000000 : 1000000000000000LL))) == 0){
            printBoard(false);
        }

        if(isValid()){
            solutionFound = true;
            break;
        }
    }while(nextCombination());

    auto stop = high_resolution_clock::now();
    auto duration = duration_cast<milliseconds>(stop - start);
    searchDuration = duration.count();

    cout << "Iteration: " << iterations << endl;
    cout << "\n=== Final Result ===" << endl;
    if(solutionFound){
        printBoard(true);
    }else{
        cout << "No solution found." << endl;
    }

    cout << "\nSearch time: " << searchDuration << "ms" << endl;
    cout << "Number of pattern checked: " << iterations << " patterns" << endl;
}

void QueensSolver::saveSolution(string filename){
    ofstream file(filename);
    if(!file.is_open()){
        cout << "Error: couldn't create file " << filename << endl;
        return;
    }

    file << "=== Queens Solution ===" << endl;
    file << "Board size: " << N << "x" << N << endl;

    if(solutionFound){
        file << "Status: solution found" << endl;
        file << "\nBoard configuration:" << endl;
        for(int i=0 ; i<N ; i++){
            for(int j=0 ; j<N ; j++){
                if(queen[i] == j){
                    file << "#";
                }else{
                    file << colorMap[i][j] << "";
                }
            }
            file << endl;
        }
    }else{
        file << "Status: no solution found" << endl;
    }

    file << "\nSearch statistics: " << endl;
    file << "Iterations: " << iterations << endl;
    file << "Search time: " << searchDuration << "ms" << endl;

    file.close();
    cout << "Solution saved to " << filename << endl;
}
