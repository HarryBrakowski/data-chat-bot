import { useEffect, useState } from 'react';
import { AllCommunityModule, ModuleRegistry } from 'ag-grid-community'; 
ModuleRegistry.registerModules([ AllCommunityModule ]);
import { AgGridReact } from 'ag-grid-react';


function DataGrid({columnDefs, rowData}) {

    const defaultColumnDefs = {
        cellClass: params => {
            return params.value === null || params.value === undefined || params.value === ''? 'empty-cell' : '';
        }
    }

    const h = 51 + rowData.length*30
    const w = 125 * columnDefs.length
    return (
        <div style={{ height: `${h}px`, width: `${w}px`}}>
            <AgGridReact
                // column settings
                defaultColDef={defaultColumnDefs}
                autoSizeStrategy={{type: 'fitGridWidth'}}

                // row settings
                rowHeight={30}
                // data
                columnDefs={columnDefs}
                rowData={rowData}
            />
        </div>
    );
};

export default DataGrid;
