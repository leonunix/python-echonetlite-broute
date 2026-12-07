# coding: utf-8
from echonet_lite import Frame, Property
import datetime
import time
import subprocess
import struct
from logging import getLogger, StreamHandler, INFO, Formatter
logger = getLogger(__name__)


class PropertyManager:
    # 応答ESV
    resESVs = [0x72, 0x7a, 0x7e]
    # 通知ESV
    infESVs = [0x73, 0x74]

    
    def __init__(self):
        self._cache = {}
        self._requests = {}

    def setWisunManager(self, wisun):
        self._wisun = wisun
        if wisun is None:
            return
        wisun.setPropertyManager(self)

    def setEthernetManager(self, ether):
        self._ether = ether
        ether.setPropertyManager(self)

    # send frame to wisun
    def sendFrametoWisun(self, frame):
        logger.info("sendFrametoWisun: %s", frame)
        self._wisun.wisunSendFrame(frame)
        
    # send frame to ethernet
    def sendFrametoEthernet(self, frame):
        logger.info("sendFrametoEthernet: %s", frame)
        self._ether.sendResponse(frame)
        
    # get frame from cache. if ttl is expired, send request to wisun
    def getFramefromCache(self, frame, addr):
        logger.info("getFramefromCache: %s", frame)
        # frame need send to wisun
        frame_need_send = False

        # check all fame properties in cache and ttl is not expired
        for property in frame.properties:
            if property.epc in self._cache:
                # check ttl is not expired, ttl expire is 30sec
                if time.time() - self.cacheEPCs[property.epc].ttl >= 30:
                    frame_need_send = True
                    break
            else:
                frame_need_send = True
                break
        
        if frame_need_send:
            # send request to wisun
            self._wisun.wisunSendFrame(frame)
        
            # wait response from wisun
            # put frame to request queue
        
            self._requests.append(frame)
            return None
        
        # return frame from cache
        res_frame = Frame.create_response(frame)
        for prop in frame.properties:
            if prop.EPC in self._cache:
                res_frame.properties.append(self._cache[prop.EPC])
                
        
        
            
        if frame.esv == 0x62:
            return self._getFramefromCache(frame)
        else:
            return self._setFramefromCache(frame)
        

    # Echonet送信（通知）
    def sendNotification(self, frame):
        if self._node is not None:
            self._node.sendto(frame.get_bytes(), ('224.0.23.0', 3610))