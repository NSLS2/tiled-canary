from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler
from tiled_check import call_url

app = FastAPI()

#Initialize the scheduler
scheduler = BackgroundScheduler()
scheduler.start()

# Schedule the function to run every 10 seconds
scheduler.add_job(call_url, 'interval', seconds=10)

@app.on_event("startup")
async def startup_event():
    """
    Event handler to start the scheduler when the FastAPI app starts.
    """
    if scheduler.state == 0 :
        scheduler.start()


@app.on_event("shutdown")
async def shutdown_event():
    """
    Event handler to shut down the scheduler when the FastAPI app shuts down.
    """
    scheduler.shutdown()


@app.get("/")
def read_root():
    """
    Root endpoint for the FastAPI app.
    """
    return {"message": "FastAPI app running with periodic curl calls."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
