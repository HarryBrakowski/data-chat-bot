import { useState } from 'react'
import Chat from './components/chat/chat';

import { queryData } from './api-calls/api-calls';

function App() {

    return (
        <div className='d-flex flex-column align-items-center justify-content-center vh-100 vw-100 bg-dark-subtle'>

            <div className='w-75 h-75'>
                <Chat onSend={queryData} />
            </div>
            
        </div>
    )
}

export default App;
