#include <iostream>
#include "queens.h"

using namespace std;

int main(){
    QueensSolver solver;
    string filename;

    cout << "Testcase filename: ";
    cin >> filename;

    if(solver.loadFile(filename)){
        solver.solve();
    }

    return 0;
}