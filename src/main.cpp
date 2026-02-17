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
        
        char saveChoice;
        cout << "\nDo you want to save the solution? (y/n): ";
        cin >> saveChoice;

        if(saveChoice == 'y' || saveChoice == 'Y'){
            string saveName;
            cout << "Enter output filename (\"solution.txt\")";
            cin >> saveName;
            solver.saveSolution(saveName);
        }
    }

    return 0;
}