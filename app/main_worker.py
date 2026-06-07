# import asyncio
# import dataclasses

# import temporalio.converter
# from temporalio.client import Client
# from temporalio.worker import Worker

# from workflow.test_signal_activities import TestSignalActivities
# from workflow.test_signal_workflows import TEST_SIGNAL_TASK_QUEUE_NAME, TestSignalWorkflow
# from workflow.test_app_activities import TestActivities
# from workflow.test_app_workflows import TEST_APP_TASK_QUEUE_NAME, TestWorkflow

# TEMPORAL_NAMESPACE=
# TEMPORAL_API_KEY=
# TEMPORAL_ADDRESS=

# async def main() -> None:
#     client: Client = await Client.connect(
#         TEMPORAL_ADDRESS,
#         api_key=TEMPORAL_API_KEY, 
#         namespace=TEMPORAL_NAMESPACE, 
#         tls=True,
#         # data_converter=dataclasses.replace(
#         #     temporalio.converter.default(), payload_codec=EncryptionCodec()
#         # ),
#     )

#     # Run the worker
#     activities = TestActivities()
#     worker: Worker = Worker(
#         client,
#         task_queue=TEST_APP_TASK_QUEUE_NAME,
#         workflows=[TestWorkflow],
#         activities=[activities.stepA, activities.stepB, activities.stepC],
#     )

#     # Run the worker
#     activities1 = TestSignalActivities()
#     worker1: Worker = Worker(
#         client,
#         task_queue=TEST_SIGNAL_TASK_QUEUE_NAME,
#         workflows=[TestSignalWorkflow],
#         activities=[activities1.updateCaseStatus, activities1.isCaseClosed],
#     )

#     print('worker started')
#     await asyncio.gather(
#         worker.run(),
#         worker1.run()
#     )


# if __name__ == "__main__":
#     asyncio.run(main())
