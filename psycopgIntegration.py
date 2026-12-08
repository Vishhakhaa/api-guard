# @app.post("/check", status_code=201)
# def check(request: URLRequest):
#     # {"received_url": request.url}
#     result= check_url(str(request.url))
#     try:
#         insert_health_check(
#             url=str(request.url),
#             status_code=result["status_code"],
#             health=result["health"],
#             response_time=result["response_time"],
#             error=result["error"]
#         )
#     except psycopg.Error:
#         raise HTTPException(
#             status_code=500,
#             detail="Database error occurred while inserting health check record."
#         )
        
#     # history_data=load_history()
#     # if history_data is None:
#     #     raise HTTPException(
#     #         status_code=500,
#     #         detail="History file is corrupted"
#     #     )
#     # history_data.append(result)
#     # save_history(history_data)
#     return result


# @app.get("/history")
# def history():
#     records = get_health_checks(
#         page=1,
#         limit=100
#     )
#     return records


# @app.get("/history")
# def history(
#     page: int = Query(1, ge=1),
#     limit: int = Query(10, ge=1, le=100),
#     health: Literal["Healthy", "Unhealthy"] | None = None,
#     url: str | None = None,
#     sort_by: Literal["id", "response_time", "checked_at"] = "id",
#     sort_order: Literal["ASC", "DESC"] = "ASC"
# ):
#     try:
#         records = get_health_checks(
#             page=page,
#             limit=limit,
#             health=health,
#             url=url,
#             sort_by=sort_by,
#             sort_order=sort_order
#         )   
#         return records
#     except psycopg.Error:
#         raise HTTPException(
#             status_code=500,
#             detail="Database error occurred while fetching health check records."
#         )

# @app.get("/summary")
# def summary():
#     try:
#         summary_data = get_health_summary()
#         return summary_data     
#     except psycopg.Error:
#         raise HTTPException(
#             status_code=500,
#             detail="Database error occurred while fetching health summary."
#         )


    # return get_health_summary()
#    history_data=load_history()
#    if history_data is None:
#         raise HTTPException(
#             status_code=500,
#             detail="History file is corrupted"
#         )
#    return generate_summary(history_data)

# @app.post("/check-multiple", status_code=201)
# def check_multiple_urls(request: MultipleURLRequest):
#     results = []
#     try:
#         for url in request.urls:
#             result = check_url(str(url))
#             results.append(result)

#         insert_multiple_health_checks(
#             results
#         )

#         return results
#     except psycopg.Error:
#         raise HTTPException(
#             status_code=500,
#             detail="Database error occurred while inserting health check records."
#         )


# @app.put('/update/{id}')
# def update_health(request: UpdateHealthRequest, id: int = Path(ge=1)):
#     try:
#         update=update_health_check(id, request.response_time)
#         if update:
#             return {"message": "Record updated successfully!"}
#         else:
#             raise HTTPException(status_code=404, detail="Record not found!")
#     except psycopg.Error:
#         raise HTTPException(
#             status_code=500,
#             detail="Database error occurred while updating health check record."
#         )



# @app.delete('/delete/{id}')
# def delete_health(id: int = Path(ge=1)):
#     try:
#         delete=delete_health_check(id)
#         if delete:
#             return {"message": "Record deleted successfully!"}
#         else:
#             raise HTTPException(status_code=404, detail="Record not found!")
#     except psycopg.Error:
#         raise HTTPException(
#             status_code=500,
#             detail="Database error occurred while deleting health check record."
#         )
