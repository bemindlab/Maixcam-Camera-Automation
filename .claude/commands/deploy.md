---
description: Deploy the application to MaixCAM Pro device
---

Deploy the MaixCAM automation application to the target device.

Steps:
1. Ask for the device IP address if not already known
2. Upload the entire project to /root/maixcam-automation on the device using scp
3. Verify the upload was successful
4. Display instructions for running the application

Use the following command structure:
```bash
scp -r . root@<device-ip>:/root/maixcam-automation/
```

After deployment, inform the user they can run the application with:
```bash
ssh root@<device-ip>
cd /root/maixcam-automation
python main.py
```
