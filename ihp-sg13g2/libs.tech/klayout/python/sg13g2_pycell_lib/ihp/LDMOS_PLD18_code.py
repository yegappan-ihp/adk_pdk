########################################################################
#
# Copyright 2025 IHP PDK Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
########################################################################
__version__ = '$Revision: #3 $'

from cni.dlo import *
from .thermal import *
from .geometry import *
from .utility_functions import *
#import numpy as np
import math
class LDMOS_PLD18(DloGen):

    @classmethod
    def defineParamSpecs(cls, specs):
        techparams=specs.tech.getTechParams()
        model='sg13_LDMOS'
        CDFVersion = techparams['CDFVersion']
        defW       = '3.74u'#techparams['LDMOS_defW']
        defNx      = '1' #techparams['LDMOS_defNG']
        defNy      = '1' #
        defCorn    = '1'
        defRF      = '0' # Select RF mode
#ifdef klayout
        specs('model', model, 'Model name')
        specs('w', defW, 'Width')
        specs('Nx', defNx, 'Number of Gates in x array')
        specs('Ny', defNy, 'Number of Gates in y array')
        specs('Corner_int', defCorn, 'Switch the PExt Layer corners ON/OFF= 1/0')
        specs('RF', defRF, 'Switch the RF mode= 1/0')

#else
        specs('cdf_version', CDFVersion, 'CDF Version')
        specs('Display', 'Selected', 'Display', ChoiceConstraint(['All', 'Selected']))
        specs('model', model, 'Model name')
        specs('w', defW, 'Width')
        specs('Nx', defNx, 'Number of Gates in x array')
        specs('Ny', defNy, 'Number of Gates in y array')
        specs('Corner_int', defCorn, 'Switch the NExt Layer corners ON/OFF= 1/0')
        specs('RF', defRF, 'Switch the RF mode= 1/0')
#endif
    def setupParams(self, params):
        # process parameter value enters by useres
        self.w  = Numeric(params['w'])*1e6
        self.l  = 0.5 # A fixed device channel length
        self.Nx = int(params['Nx'])
        self.Ny = int(params['Ny'])
        self.RF = int(params['RF'])
        self.Corn = int(params['Corner_int'])
        self.wmin = 1.1 #Minimum allowed width in um
        self.wmax = 10 #Maximum allowed width in um

    def genLayout(self):
         w=self.w
         wmin=self.wmin
         wmax=self.wmax
         Nx=self.Nx
         Ny=self.Ny
         RF=self.RF
         Corn=self.Corn
         l=self.l
         techparams      = self.tech.getTechParams()
         self.techparams = techparams
         self.epsilon    = techparams['epsilon1']
         Cell = self.__class__.__name__
         #*************************************************************************
         #*
         #* Cell Properties
         #*
         #************************************************************************

         dbReplaceProp(self, 'ivCellType', 'graphic')
         dbReplaceProp(self, 'viewSubType', 'maskLayoutParamCell')
         dbReplaceProp(self, 'instNamePrefix', 'M')
         dbReplaceProp(self, 'function', 'transistor')
         dbReplaceProp(self, 'pcellVersion', '$Revision: 1.0 $')
         dbReplaceProp(self, 'pin#', 5)
         #*************************************************************************
         #*
         #* Layer Definitions
         #*
         #************************************************************************
         metal1_layer = Layer('Metal1','drawing')
         metal1_layer_pin = Layer('Metal1', 'pin')
         metal2_layer_drawing=Layer('Metal2','drawing')
         metal3_layer_drawing=Layer('Metal3','drawing')
         metal4_layer_drawing=Layer('Metal4','drawing')
         metal5_layer_drawing=Layer('Metal5','drawing')
         activ_layer = Layer('Activ', 'drawing')
         via1_layer=Layer('Via1','drawing')
         via2_layer=Layer('Via2','drawing')
         via3_layer=Layer('Via3','drawing')
         via4_layer=Layer('Via4','drawing')
         poly_layer = Layer('GatPoly', 'drawing')
         poly_layer_pin = Layer('GatPoly', 'pin')
         nbulay_block=Layer('nBuLay','block')
         nbulay_drawing=Layer('nBuLay','drawing')
         P_Well=Layer('PWell','block')
         N_Well_drawing=Layer('NWell','drawing')
         nSD_layer_drawing=Layer('nSD','drawing')
         nSD_layer_block=Layer('nSD', 'block')
         pSD_layer_drawing=Layer('pSD','drawing')
         salBlock_layer=Layer('SalBlock', 'drawing')
         Cont_Layer=Layer('Cont', 'drawing')
         text_layer_drawing=Layer('TEXT','drawing')
         EXTBlock_layer=Layer('EXTBlock','drawing')
         redbulay=Layer('RedBuLay','drawing')
         PLDD_Layer=Layer('PLDD','drawing')
         PExt_layer=Layer('PExt','drawing')
         INLDPWL_layer=Layer('INLDPWL','drawing')
         #*************************************************************************
         #*
         #* Generic Design Rule Definitions
         #*
         #************************************************************************
         epsilon = techparams['epsilon1']
         endcap = techparams['M1_c1']
         cont_size = techparams['Cnt_a']
         cont_dist = techparams['Cnt_b']
         cont_Activ_overRec = techparams['Cnt_c']
         cont_metal1_over = 0.07 #techparams['M1_c']
         gatpoly_Activ_over = techparams['Gat_c']
         gatpoly_cont_dist = techparams['Cnt_f']
         smallw_gatpoly_cont_dist = cont_Activ_overRec+techparams['Gat_d']
         contActMin = 2*cont_Activ_overRec+cont_size
         dbReplaceProp(self, 'pin#', 5)
         w = GridFix(w)
         l = GridFix(l)
         #*************************************************************************
         #*
         #* Main body of code
         #*
         #************************************************************************
         if endcap<cont_metal1_over:
             endcap=cont_metal1_over
         if w<contActMin-epsilon:
             gatepoly_cont_dist=smallw_cont_dist
         
         if w < wmin-self.epsilon :
            hiGetAttention()
            print('Warning message: the width is smaller than the minimum allowed limit wmin Width < '+str(wmin))
            w = wmin
         if w > wmax :
            hiGetAttention()
            print('Warning message: the width exceeds the maximum allowed limit wmax Width > '+str(wmax))
            w = wmax
         xoffset_active=0.0
         xdiff_beg=1.46
         ydiff_beg=3.88
         Ld=2.6
         Lg=0.4
         act_offset=2.42
         ydiff_end=4.38
         drain_offset=0.34
         source_offset=7.37
         xbeg_polycont=xdiff_beg+0.35 #3.21
         xend_polycont=xbeg_polycont+0.3 #3.51
         poly_width=0.4
         xbeg_poly=xdiff_beg+0.24 #1.7
         xend_poly=xbeg_poly+poly_width #3.54
         ybeg_poly=2.55
         ybeg_polycont=ybeg_poly
         yend_polycont=ybeg_polycont+0.33
         ybeg_temp=ybeg_poly+0.29 #3.41
         ybeg_temp1_poly=ybeg_poly+0.41 #3.43
         yend_temp1_poly=ybeg_temp1_poly+0.59 #3.9
         print("the cont size is: %s", cont_size)
         polycont_thick=0.13
         
         xbeg_salblock=0.52
         xend_salblock=9.7389
         ybeg_salblock=0.52
         xbeg_redbulay=0.0
         xend_redbulay=10.26
         pwell_offset=3
         stepX=xend_redbulay-xbeg_redbulay-1.12
         ybeg_temp2_poly=ybeg_poly+(yend_polycont-ybeg_polycont)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.28 #5.2
         
         yend_temp2_poly= ybeg_poly+(yend_polycont-ybeg_polycont)+w+2*(yend_temp1_poly-ybeg_temp1_poly)+0.28 #5.7
         yend_temp=ybeg_poly+(yend_polycont-ybeg_polycont)+(yend_temp2_poly-ybeg_temp2_poly)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.28 #5.68
         yend_poly=ybeg_poly+2*(yend_polycont-ybeg_polycont)+(yend_temp2_poly-ybeg_temp2_poly)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.36 #5.98
         yend_salblock=yend_poly+2.03
         xanz=fix((w-2*cont_Activ_overRec+cont_dist)/(cont_size+cont_dist)+epsilon)
         w1=xanz*(cont_size+cont_dist)-cont_dist+cont_Activ_overRec
         xoffset=(w-w1)/2
         xoffset=GridFix(xoffset)
         diffoffset=0
         redbulay_offset=0.64
         nbulay_offset=0.84
         ybeg_pwell=-pwell_offset#ybeg_poly-pwell_offset
         yend_pwell= yend_poly+act_offset+0.13+pwell_offset#yend_poly+pwell_offset
         ybeg_redbulay=ybeg_poly-act_offset-0.13
         yend_redbulay=yend_poly+act_offset+0.13
         stepY=yend_redbulay-ybeg_redbulay-0.86-4.74
         nbulay_width=1
         if w<contActMin:
             xoffset=0
             diffoffset=(contActMin-w)/2
             diffoffset=Snap(diffoffset)
         lcon=w-2*cont_Activ_overRec
         distc=cont_size+cont_dist
         ncont=fix((w-2*cont_Activ_overRec+cont_dist)/(cont_size+cont_dist)+epsilon)
         if zerop(ncont):
            ncont=1
            
         diff_cont_offset = GridFix((w-2*cont_Activ_overRec-ncont*cont_size-(ncont-1)*cont_dist)/2)
         xbeg=0
         # draw the cont row
         for yindex in range(int(math.floor(Ny))):
            for xindex in range(int(math.floor(Nx))):
                xcont_beg = xdiff_beg+cont_Activ_overRec
                ycont_beg =ybeg_poly+(yend_polycont-ybeg_polycont)+(yend_temp1_poly-ybeg_temp1_poly) #ydiff_beg+cont_Activ_overRec      
                ycont_cnt = ycont_beg+diffoffset+diff_cont_offset
                xcont_end = xcont_beg+cont_size
                SDcont_offset=0.7
                # calculate bot and top cont position
                yMet1 = ycont_cnt-endcap+0.5;#SDcont_offset #0.2
                yMet2 = ycont_cnt+w +0.28 #cont_size +(ncont-1)*distc #+endcap
                contactArray(self, 0, Cont_Layer, xcont_beg+xindex*stepX-0.155, yMet1+yindex*stepY-0.08, xcont_end+xindex*stepX-0.105, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, xcont_beg+source_offset+xindex*stepX-0.2, yMet1+yindex*stepY-0.08, xcont_end+source_offset+xindex*stepX-0.2, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)
                
                contactArray(self, 0, via1_layer, xcont_beg+xindex*stepX-0.12, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.04, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                contactArray(self, 0, via1_layer, xcont_beg+source_offset+xindex*stepX-0.265, yMet1+yindex*stepY-0.13, xcont_end+source_offset+xindex*stepX-0.235, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.225, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.085, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.245, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.105, yMet2+yindex*stepY-SDcont_offset+0.34))
                
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.23, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.08, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.25, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.1, yMet2+yindex*stepY-SDcont_offset+0.34))
                if xindex==0 and yindex==0:
                	MkPin(self, 'S', 3, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.225, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.085, yMet2+yindex*stepY-SDcont_offset+0.34), metal1_layer_pin)
                if Ny>1 or Nx>1:
                       dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.23, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.08, yMet2+yindex*stepY-SDcont_offset+0.34))
                       dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.25, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.1, yMet2+yindex*stepY-SDcont_offset+0.34))
                       contactArray(self, 0, via2_layer, xcont_beg+xindex*stepX-0.12, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.04, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                       contactArray(self, 0, via2_layer, xcont_beg+source_offset+xindex*stepX-0.265, yMet1+yindex*stepY-0.13, xcont_end+source_offset+xindex*stepX-0.235, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                
                Scont_Rect1=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.14, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.34))
                Scont_Rect2=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.26, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.19, yMet2+yindex*stepY-SDcont_offset+0.34))
                
                #if w > contActMin :
                #   MkPin(self, 'S', 3, Box(xcont_beg-cont_metal1_over, yMet1, xcont_end+cont_metal1_over, yMet2), metal1_layer)
                #else :
                #    MkPin(self, 'S', 3, Box(xcont_beg-cont_metal1_over, yMet1, xcont_end+cont_metal1_over, yMet2), metal1_layer)

                #*****************************************************************
                #                     Drain Contact
                #******************************************************************
                # draw the cont row
                xcont_beg = xdiff_beg+cont_Activ_overRec+l+Ld+Lg
                ycont_beg = ydiff_beg+cont_Activ_overRec
                ycont_cnt = ycont_beg+diffoffset+diff_cont_offset
                xcont_end = xcont_beg+cont_size

                # draw contacts
                # LI and Metall
                contactArray(self, 0, Cont_Layer, xcont_beg+xindex*stepX-0.15, yMet1+yindex*stepY-0.08, xcont_end+xindex*stepX-0.15, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, xcont_beg+drain_offset+xindex*stepX-0.15, yMet1+yindex*stepY-0.08, xcont_end+drain_offset+xindex*stepX-0.15, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)

                contactArray(self, 0, via1_layer, xcont_beg+xindex*stepX-0.2, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.17, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                contactArray(self, 0, via1_layer, xcont_beg+drain_offset+xindex*stepX-0.13, yMet1+yindex*stepY-0.13, xcont_end+drain_offset+xindex*stepX-0.1, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xcont_beg+xindex*stepX-0.2, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.17, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via2_layer, xcont_beg+drain_offset+xindex*stepX-0.13, yMet1+yindex*stepY-0.13, xcont_end+drain_offset+xindex*stepX-0.1, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via3_layer, xcont_beg+xindex*stepX-0.2, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.17, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via3_layer, xcont_beg+drain_offset+xindex*stepX-0.13, yMet1+yindex*stepY-0.13, xcont_end+drain_offset+xindex*stepX-0.1, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via4_layer, xcont_beg+xindex*stepX-0.2, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.17, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via4_layer, xcont_beg+drain_offset+xindex*stepX-0.13, yMet1+yindex*stepY-0.13, xcont_end+drain_offset+xindex*stepX-0.1, yMet2+yindex*stepY-SDcont_offset+0.36, 0, cont_Activ_overRec, 0.19, 0.22)


                Dcont_Rect1=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.16, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.14, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.18, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                if xindex==0 and yindex==0:
                	MkPin(self, 'D', 1, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.18, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34), metal1_layer_pin)
                
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.18, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                if Ny>1 or Nx>1:
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.18, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                	dbCreateRect(self, metal4_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.18, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                	
                
                Dcont_Rect2=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+drain_offset+xindex*stepX-0.15, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.15, yMet2+yindex*stepY-SDcont_offset+0.29))
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.15, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.15, yMet2+yindex*stepY-SDcont_offset+0.29))
                #if w > contActMin :
                #  MkPin(self, 'D', 3, Box(xcont_beg-cont_metal1_over, yMet1, xcont_end+cont_metal1_over, yMet2), metal1_layer)
                #else :
                #  MkPin(self, 'D', 3, Box(xcont_beg-cont_metal1_over, yMet1, xcont_end+cont_metal1_over, yMet2), metal1_layer)
                #********************************************************************
                #                Gate Contact
                #********************************************************************
                ymet2_offset=0.12
                cont_lay_yoffset=0.31 
                contactArray(self, 0, Cont_Layer, xbeg_polycont+xindex*stepX-0.06, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.12, xend_polycont+xindex*stepX-0.06, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY, 0, cont_Activ_overRec, cont_size, 0.6*(yend_temp-ybeg_temp))
                contactArray(self, 0, via1_layer, xbeg_polycont+xindex*stepX-0.06, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+xindex*stepX-0.06, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xbeg_polycont+xindex*stepX-0.06, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+xindex*stepX-0.06, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                	contactArray(self, 0, via3_layer, xbeg_polycont+xindex*stepX-0.06, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+xindex*stepX-0.06, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                gate_cont_rect1=Rect(metal1_layer, Box(xbeg_polycont+xindex*stepX-0.06, ybeg_poly+yindex*stepY+0.1, xend_polycont+xindex*stepX-0.06,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal1_layer, Box(xbeg_polycont+xindex*stepX-0.06,ybeg_temp+yindex*stepY+0.11,xend_polycont+xindex*stepX-0.06,yend_temp+yindex*stepY+0.01))
                gate_cont_1=dbLayerXor( metal1_layer, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #***************************************************************************************
                gate_cont_rect1=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06, ybeg_poly+yindex*stepY+0.1, xend_polycont+xindex*stepX-0.06,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06,ybeg_temp+yindex*stepY+0.11,xend_polycont+xindex*stepX-0.06,yend_temp+yindex*stepY-0.01))
                gate_cont_1=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
         
                gate_cont_rect1=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06, ybeg_poly-ymet2_offset+yindex*stepY+0.17, xend_polycont+xindex*stepX-0.06,yend_poly+ymet2_offset+yindex*stepY-0.17))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+xindex*stepX-0.06,yend_temp-ymet2_offset+yindex*stepY-0.02))
                gate_cont_1=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #***************************************************************************************
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06, ybeg_poly+yindex*stepY+0.1, xend_polycont+xindex*stepX-0.06,yend_poly+yindex*stepY-0.1))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06,ybeg_temp+yindex*stepY+0.11,xend_polycont+xindex*stepX-0.06,yend_temp+yindex*stepY-0.01))
                	gate_cont_1=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
         
                	gate_cont_rect1=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06, ybeg_poly-ymet2_offset+yindex*stepY+0.17, xend_polycont+xindex*stepX-0.06,yend_poly+ymet2_offset+yindex*stepY-0.17))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.06,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+xindex*stepX-0.06,yend_temp-ymet2_offset+yindex*stepY-0.02))
                	gate_cont_1=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #***************************************************************************************
                contactArray(self, 0, Cont_Layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.12, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY, 0, cont_Activ_overRec, cont_size, 0.6*(yend_temp-ybeg_temp))
                contactArray(self, 0, via1_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.035, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.035, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                	contactArray(self, 0, via3_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.035, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                gate_cont_rect1=Rect(metal1_layer,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_poly+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal1_layer, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_temp+yindex*stepY+0.11,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.06,yend_temp+yindex*stepY+0.01))
                gate_cont_2=dbLayerXor(metal1_layer, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #********************************************************************************************
                gate_cont_rect1=Rect(metal2_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_poly+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.06,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.06,ybeg_temp+yindex*stepY+0.11,xend_polycont+2*(Ld+Lg)+xindex*stepX +0.06+drain_offset,yend_temp+yindex*stepY-0.01))
                gate_cont_2=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
         
                gate_cont_rect1=Rect(metal2_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_poly-ymet2_offset+yindex*stepY+0.17,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,yend_poly+ymet2_offset+yindex*stepY-0.17))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.06,yend_temp-ymet2_offset+yindex*stepY-0.02))
                gate_cont_2=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #**************************************************************
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal3_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_poly+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.06,yend_poly+yindex*stepY-0.1))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.06,ybeg_temp+yindex*stepY+0.11,xend_polycont+2*(Ld+Lg)+xindex*stepX +0.06+drain_offset,yend_temp+yindex*stepY-0.01))
                	gate_cont_2=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
         
                	gate_cont_rect1=Rect(metal3_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_poly-ymet2_offset+yindex*stepY+0.17,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,yend_poly+ymet2_offset+yindex*stepY-0.17))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.06,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.06,yend_temp-ymet2_offset+yindex*stepY-0.02))
                	gate_cont_2=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #**************************************************************
                #
                #     Gate Poly1
                #
                #***************************************************************
                if Ny>1:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly+yindex*stepY+0.09,xend_poly+xindex*stepX,yend_poly+yindex*stepY-0.09))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX, ybeg_temp1_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX,ybeg_temp2_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly1=dbLayerXor(poly_layer, temp,polyRect3)
                	if yindex==0:
                		Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly+yindex*stepY,xend_poly+xindex*stepX,ybeg_poly+yindex*stepY+0.09))
                	elif yindex==Ny-1:
                		Rect(poly_layer, Box(xbeg_poly+xindex*stepX,yend_poly+yindex*stepY-0.09,xend_poly+xindex*stepX,yend_poly+yindex*stepY))
                else: 
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly+yindex*stepY,xend_poly+xindex*stepX,yend_poly+yindex*stepY))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX, ybeg_temp1_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX,ybeg_temp2_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly1=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(temp)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                if xindex==0 and yindex==0:
                	MkPin(self, 'G', 2, Box(xbeg_poly+xindex*stepX,yend_temp1_poly+yindex*stepY,xend_poly+xindex*stepX,ybeg_temp2_poly+yindex*stepY), poly_layer_pin)
                #*************************************************************
                #
                #         Gate Poly2
                #  
                #*************************************************************
                poly2_xoffset=0.12
                if Ny>1:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY+0.09,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY-0.09))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset, ybeg_temp1_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_temp2_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly2=dbLayerXor(poly_layer, temp,polyRect3)
                	if yindex==0:
                		Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY+0.09))
                	elif yindex==Ny-1:
                		Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY-0.09,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY))
                else:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset, ybeg_temp1_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_temp2_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly2=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                dbDeleteObject(temp)
                
                #*********************************************************************
                #                     salBlock 
                #
                #*************************************************************
                if Ny>1 or Nx>1:
                	salblockRect1=dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.2, ybeg_salblock+yindex*stepY+2.02, xend_salblock+xindex*stepX+0.001-0.2, yend_salblock+yindex*stepY-2.02))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.2, ybeg_salblock, xend_salblock+xindex*stepX+0.001-0.2, ybeg_salblock+2.02))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.2, yend_salblock+(Ny-1)*stepY-2.02, xend_salblock+xindex*stepX+0.001-0.2, yend_salblock+(Ny-1)*stepY))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock, ybeg_salblock, xbeg_salblock+0.2, yend_salblock+(Ny-1)*stepY))
                	dbCreateRect(self, salBlock_layer, Box(xend_salblock+(Nx-1)*stepX+0.001-0.2, ybeg_salblock, xend_salblock+(Nx-1)*stepX+0.001, yend_salblock+(Ny-1)*stepY))
                else:
                	salblockRect1=dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX, ybeg_salblock+yindex*stepY, xend_salblock+xindex*stepX+0.001, yend_salblock+yindex*stepY))
                polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX-0.01,ybeg_poly-0.01+yindex*stepY,xend_poly+xindex*stepX+0.01,yend_poly+0.01+yindex*stepY))
                polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX+0.01, ybeg_temp1_poly+0.01+yindex*stepY,xend_poly+xindex*stepX+0.01,yend_temp1_poly+yindex*stepY+0.08))
                polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX+0.01,ybeg_temp2_poly+yindex*stepY-0.08,xend_poly+xindex*stepX+0.01,yend_temp2_poly-0.01+yindex*stepY))
                temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                poly1_sal=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(temp)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                
                poly2_xoffset=0.12
                polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01,ybeg_poly-0.01+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.01,yend_poly+0.01+yindex*stepY))
                polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01, ybeg_temp1_poly+0.01+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset-0.01,yend_temp1_poly+yindex*stepY+0.08))
                polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01,ybeg_temp2_poly+yindex*stepY-0.08,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset-0.01,yend_temp2_poly-0.01+yindex*stepY))
                temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                poly2_sal=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                dbDeleteObject(temp)
                
                temp1=dbLayerXor(salBlock_layer, salblockRect1,Scont_Rect1)
                dbDeleteObject(salblockRect1)
                temp2=dbLayerXor(salBlock_layer, temp1,Scont_Rect2)
                dbDeleteObject(temp1)
                temp3=dbLayerXor(salBlock_layer, temp2,Dcont_Rect1)
                dbDeleteObject(temp2)
                #temp4=dbLayerXor(salBlock_layer, temp3,Dcont_Rect2)
                #dbDeleteObject(temp3)
                temp5=dbLayerXor(salBlock_layer, temp3,poly1_sal)
                dbDeleteObject(temp3)
                salblockRect=dbLayerXor(salBlock_layer, temp5,poly2_sal)
                dbDeleteObject(temp5)
                dbDeleteObject(Scont_Rect1)
                dbDeleteObject(Scont_Rect2)
                dbDeleteObject(poly1_sal)
                dbDeleteObject(poly2_sal)
                dbCreateRect(self, salBlock_layer, Box(xbeg_poly+xindex*stepX-0.09, yMet1+yindex*stepY-0.11, xbeg_poly+xindex*stepX-0.01, yMet1+yindex*stepY-0.03))
                dbCreateRect(self, salBlock_layer, Box(xbeg_poly+xindex*stepX-0.09, yMet2+yindex*stepY-SDcont_offset+0.26, xbeg_poly+xindex*stepX-0.01, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, salBlock_layer, Box(xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.01, yMet1+yindex*stepY-0.11, xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.09, yMet1+yindex*stepY-0.03))
                dbCreateRect(self, salBlock_layer, Box(xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.01, yMet2+yindex*stepY-SDcont_offset+0.26, xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.09, yMet2+yindex*stepY-SDcont_offset+0.34))
                
                # *********************PWell**************************************
                pwell_block_width=6.54
                xbeg_pwell= -pwell_offset#xbeg_poly+0.5*(xend_poly-xbeg_poly)+xindex*stepX-0.075 #3.26+xindex*stepX
                xend_pwell=10.26+pwell_offset#xbeg_poly+0.5*(xend_poly-xbeg_poly)+xindex*stepX+pwell_block_width-0.075#6.2+xindex*stepX
                
                NLDD_offset=0.20
                xbeg_NLDD=1.92+xindex*stepX
                xend_NLDD=8.34+xindex*stepX
                ybeg_NLDD=yend_temp1_poly+yindex*stepY+0.1 #yMet1 -NLDD_offset-0.14
                yend_NLDD=ybeg_temp2_poly+yindex*stepY-0.1 #yMet2 -NLDD_offset#+0.16
                Next_width=0.83
                xbeg_Next1=1.12+xindex*stepX
                xend_Next1=xbeg_Next1+Next_width
                xbeg_Next2=xend_NLDD-0.03
                xend_Next2=xbeg_Next2+Next_width
                nSD_draw_width=0.88
                #dbCreateRect(self, P_Well, Box(xbeg_pwell,ybeg_pwell+yindex*stepY, xend_pwell+xindex*stepX ,yend_pwell+yindex*stepY))
                dbCreateRect(self, PLDD_Layer, Box(xbeg_NLDD+0.03, ybeg_NLDD, xend_NLDD-0.03, yend_NLDD))
                dbCreateRect(self, PExt_layer, Box(xbeg_Next1, ybeg_NLDD, xend_Next1,yend_NLDD))
                dbCreateRect(self, PExt_layer, Box(xbeg_Next2, ybeg_NLDD, xend_Next2,yend_NLDD))
                dbCreateRect(self, pSD_layer_drawing, Box(xbeg_Next1+0.1, ybeg_NLDD+0.1, xbeg_Next1+0.03+nSD_draw_width,yend_NLDD-0.1))
                dbCreateRect(self, pSD_layer_drawing, Box(4.7+xindex*stepX, ybeg_NLDD+0.05, 5.56+xindex*stepX,yend_NLDD-0.05))
                dbCreateRect(self, pSD_layer_drawing, Box(xend_Next2-0.03-nSD_draw_width, ybeg_NLDD+0.1, xend_Next2-0.1,yend_NLDD-0.1))
                if Corn==1:
                	dbCreateRect(self, PExt_layer, Box(xbeg_Next1-0.07, ybeg_NLDD-0.07, xbeg_Next1+0.125, ybeg_NLDD+0.125))
                	dbCreateRect(self, PExt_layer, Box(xbeg_Next1-0.07,yend_NLDD-0.125, xbeg_Next1+0.125,yend_NLDD+0.07))
                	dbCreateRect(self, PExt_layer, Box(xend_Next2-0.125, ybeg_NLDD-0.07, xend_Next2+0.07, ybeg_NLDD+0.125))
                	dbCreateRect(self, PExt_layer, Box(xend_Next2-0.125,yend_NLDD-0.125, xend_Next2+0.07,yend_NLDD+0.07))
                #********************************************************************
                #
                #                       Active Layer
                #
                #****************************************************************
                xbeg_act=0.13
                xend_act=10.13
                act_y1_row = ybeg_poly - act_offset + yindex * stepY
                act_y2_row = yend_poly + act_offset + yindex * stepY

                act_hole_w = 0.54
                if yindex == 0:
                    lower_offset = 2.35
                    lower_h = 0.54
                else:
                    lower_offset = 2.45
                    lower_h = 0.44

                if yindex == Ny - 1:
                    upper_offset = 2.35
                    upper_h = 0.54
                else:
                    upper_offset = 2.45
                    upper_h = 0.44

                hL_x1 = 1.63 + xindex * stepX
                hL_x2 = hL_x1 + act_hole_w
                hR_x1 = hL_x1 + 6.46
                hR_x2 = hR_x1 + act_hole_w

                lower_y1 = act_y1_row + lower_offset
                lower_y2 = lower_y1 + lower_h
                upper_y2 = act_y2_row - upper_offset
                upper_y1 = upper_y2 - upper_h

                if not hasattr(self, '_act_holes_pld'):
                    self._act_holes_pld = {}
                for (hx1, hx2) in [(hL_x1, hL_x2), (hR_x1, hR_x2)]:
                    key = (xindex, round(hx1, 6), round(hx2, 6))
                    if key not in self._act_holes_pld:
                        self._act_holes_pld[key] = []
                    self._act_holes_pld[key].append((lower_y1, lower_y2))
                    self._act_holes_pld[key].append((upper_y1, upper_y2))
                
                #*********************************************************************
                #                   nSD drawing
                #********************************************************************
                nSD_thick=0.62
                if Ny>1 or Nx>1:
                	if xindex==0:
                		nSD_Rect1=dbCreateRect(self,nSD_layer_drawing, Box(xbeg_act+xindex*stepX-0.13,ybeg_poly-act_offset-0.13, xbeg_act+xindex*stepX+nSD_thick-0.13,yend_poly+act_offset+(Ny-1)*stepY+0.13))
                	else:
                		nSD_Rect1=dbCreateRect(self,nSD_layer_drawing, Box(xbeg_act+xindex*stepX-0.02+0.2,ybeg_poly-act_offset-0.13, xbeg_act+xindex*stepX+nSD_thick-0.14+0.2,yend_poly+act_offset+(Ny-1)*stepY+0.12))
                else:
                	nSD_Rect1=dbCreateRect(self,nSD_layer_drawing, Box(xbeg_act+xindex*stepX-0.13,ybeg_poly-act_offset-0.13, xbeg_act+xindex*stepX+nSD_thick-0.13,yend_poly+act_offset+(Ny-1)*stepY+0.13))
                
                #*********************************************************************
                #                   met1 ring drawing
                #********************************************************************
                met1_thick=0.3
                #met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+xindex*stepX+0.08,ybeg_poly-act_offset+0.08, xbeg_act+xindex*stepX+met1_thick+0.08,yend_poly+act_offset+(Ny-1)*stepY-0.08))
                if Ny>1 or Nx>1:
                	
                	if xindex==0:
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.08, ybeg_poly-act_offset+0.5+0.13, xbeg_act+xindex*stepX+met1_thick+0.08, yend_poly+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                		met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+xindex*stepX+0.08,ybeg_poly-act_offset+0.08, xbeg_act+xindex*stepX+met1_thick+0.08,yend_poly+act_offset+(Ny-1)*stepY-0.08))
                	#elif xindex==Nx-1:
                	#	contactArray(self, 0, Cont_Layer, xbeg_act+(Nx-1)*stepX+0.08, ybeg_poly-act_offset+0.5+0.13, xbeg_act+(Nx-1)*stepX+met1_thick+0.08, yend_poly+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	else:
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.28, ybeg_poly-act_offset+yindex*stepY+3.63-0.08, xbeg_act+xindex*stepX+met1_thick+0.28, yend_poly+act_offset+yindex*stepY-3.5-0.08, 0, cont_Activ_overRec, cont_size, cont_dist)
                		met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+xindex*stepX+0.28,ybeg_poly-act_offset+0.08, xbeg_act+xindex*stepX+met1_thick+0.28,yend_poly+act_offset+(Ny-1)*stepY-0.08))
                else:
                	contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.08, ybeg_poly-act_offset+0.5+0.13, xbeg_act+xindex*stepX+met1_thick+0.08, yend_poly+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+xindex*stepX+0.08,ybeg_poly-act_offset+0.08, xbeg_act+xindex*stepX+met1_thick+0.08,yend_poly+act_offset+(Ny-1)*stepY-0.08))
                #******************************************************************
                #                     BuLay
                #*********************************************************************
                dbCreateRect(self, redbulay, Box(xbeg_redbulay+xindex*stepX,ybeg_redbulay+yindex*stepY, xend_redbulay+xindex*stepX, yend_redbulay+yindex*stepY))
                #dbCreateRect(self, INLDPWL_layer, Box(xbeg_redbulay+xindex*stepX,ybeg_redbulay+yindex*stepY, xend_redbulay+xindex*stepX,yend_redbulay+yindex*stepY))
                #*****************************************************************************************
                #          NWell Drawing
                #*****************************************************************************************
                Nwell_Rect1=dbCreateRect(self, N_Well_drawing, Box(0.0+xindex*stepX, 0+yindex*stepY, 1.86+xindex*stepX, yend_poly+act_offset++yindex*stepY+0.13))
                Nwell_Rect2=dbCreateRect(self, N_Well_drawing, Box(8.4+xindex*stepX, 0+yindex*stepY, 10.26+xindex*stepX, yend_poly+act_offset+yindex*stepY+0.13))
                Nwell_Rect3=dbCreateRect(self, N_Well_drawing, Box(1.8+xindex*stepX,0,8.6+xindex*stepX,0.62))
                Nwell_Rect3=dbCreateRect(self, N_Well_drawing, Box(1.8+xindex*stepX,1.93+yend_poly+(Ny-1)*stepY,8.6+xindex*stepX,1.93+yend_poly+(Ny-1)*stepY+0.62))
                Nwell=dbLayerXor(N_Well_drawing, Nwell_Rect1,Nwell_Rect2)
                dbDeleteObject(Nwell_Rect1)
                dbDeleteObject(Nwell_Rect2)

         xbeg_act = 0.13
         xend_act = 10.13
         for xindex in range(int(math.floor(Nx))):
             act_x1_g = xbeg_act + xindex * stepX
             act_x2_g = xend_act + xindex * stepX
             act_y1_g = ybeg_poly - act_offset
             act_y2_g = yend_poly + act_offset + (Ny - 1) * stepY
             act_global = Rect(activ_layer, Box(act_x1_g, act_y1_g, act_x2_g, act_y2_g))
             current = act_global

             col_keys = [k for k in self._act_holes_pld if k[0] == xindex]
             for key in col_keys:
                 hx1, hx2 = key[1], key[2]
                 raw = sorted(self._act_holes_pld[key])
                 merged = []
                 for (a, b) in raw:
                     if merged and a <= merged[-1][1] + 1e-6:
                         merged[-1] = (merged[-1][0], max(merged[-1][1], b))
                     else:
                         merged.append([a, b])

                 for (hy1, hy2) in merged:
                     hole = Rect(activ_layer, Box(hx1, hy1, hx2, hy2))
                     tmp = dbLayerXor(activ_layer, current, hole)
                     dbDeleteObject(current)
                     dbDeleteObject(hole)
                     current = tmp

         if hasattr(self, '_act_holes_pld'):
             del self._act_holes_pld

         contactArray(self, 0, Cont_Layer, xbeg_act+0.5, yend_poly+act_offset+(Ny-1)*stepY-met1_thick-0.08, xend_act+(Nx-1)*stepX-0.5, yend_poly+act_offset+(Ny-1)*stepY-0.08, cont_Activ_overRec, 0, cont_size, cont_dist)
         
         contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.08, ybeg_poly-act_offset+0.5, xend_act+(Nx-1)*stepX-0.08, yend_poly+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
         cont1=contactArray(self, 0, Cont_Layer, xbeg_act+0.5, ybeg_poly-act_offset+0.08, xend_act+(Nx-1)*stepX-0.4, ybeg_poly-act_offset+met1_thick+0.08, cont_Activ_overRec, 0, cont_size, cont_dist)
         
         met1_Rect2=dbCreateRect(self,metal1_layer, Box(xend_act+(Nx-1)*stepX-met1_thick-0.08,ybeg_poly-act_offset+0.08, xend_act+(Nx-1)*stepX-0.08,yend_poly+act_offset+(Ny-1)*stepY-0.08))
         met1_Rect3=dbCreateRect(self,metal1_layer, Box(xbeg_act+0.08,ybeg_poly-act_offset+0.08, xend_act+(Nx-1)*stepX-0.08,ybeg_poly-act_offset+met1_thick+0.08))
         met1_Rect4=dbCreateRect(self,metal1_layer, Box(xbeg_act+0.08,yend_poly+act_offset+(Ny-1)*stepY-met1_thick-0.08, xend_act+(Nx-1)*stepX-0.08,yend_poly+act_offset+(Ny-1)*stepY-0.08))
         
         nSD_Rect2=dbCreateRect(self,nSD_layer_drawing, Box(xend_act+(Nx-1)*stepX-nSD_thick+0.13,ybeg_poly-act_offset-0.13, xend_act+(Nx-1)*stepX+0.13,yend_poly+act_offset+(Ny-1)*stepY+0.13))
         nSD_Rect3=dbCreateRect(self,nSD_layer_drawing, Box(xbeg_act-0.13,ybeg_poly-act_offset-0.13, xend_act+(Nx-1)*stepX+0.13,ybeg_poly-act_offset+nSD_thick-0.13))
         nSD_Rect4=dbCreateRect(self,nSD_layer_drawing, Box(xbeg_act-0.13,yend_poly+act_offset+(Ny-1)*stepY-nSD_thick+0.13, xend_act+(Nx-1)*stepX+0.13,yend_poly+act_offset+(Ny-1)*stepY+0.13))
         #dbCreateRect(self, nSD_layer_block, Box(0.0, 0, 10.26+(Nx-1)*stepX, 8.26+(Ny-1)*stepY))
         dbCreateRect(self, nSD_layer_block, Box(0.0, 0, 10.26+(Nx-1)*stepX, yend_poly+act_offset+(Ny-1)*stepY+0.13))
         dbCreateRect(self, EXTBlock_layer, Box(0.0, 0, 10.26+(Nx-1)*stepX, yend_poly+act_offset+(Ny-1)*stepY+0.13))
         dbCreateRect(self, nbulay_block, Box(0.0,0,10.26+(Nx-1)*stepX,yend_poly+act_offset+(Ny-1)*stepY+0.13))

         
         
         dbCreateRect(self, P_Well, Box(xbeg_pwell,ybeg_pwell, xend_pwell+(Nx-1)*stepX ,yend_pwell+(Ny-1)*stepY))
         #*****************************************************************************************
         #          Active region 
         #*****************************************************************************************
         
         
         
         #*****************************************************************************************************************************************
         #                  Backend Metal Contacts
         #*****************************************************************************************************************************************
         
         if Ny>1 or Nx>1:
         	#*************************************Metal1 Contacts*************************************************************************************************
         	if RF==1:
         		dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,ybeg_pwell-act_offset+met1_thick+4.12, xend_act+(Nx-1)*stepX-0.11,ybeg_pwell-act_offset+7.42))
         		dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-7.22, xend_act+(Nx-1)*stepX-0.11,yend_pwell+act_offset+(Ny-1)*stepY-4.52))
         	#*************************************Metal2 Contact***************************************************************************************************
         	dbCreateRect(self,metal2_layer_drawing, Box(xbeg_act+0.96-0.12,ybeg_pwell-act_offset+met1_thick+1.92-0.6, xend_act+(Nx-1)*stepX-0.93+0.09,ybeg_pwell-act_offset+6.22-0.6))
         	dbCreateRect(self,metal2_layer_drawing, Box(xbeg_act+0.96-0.12,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-5.1, xend_act+(Nx-1)*stepX-0.93+0.09,yend_pwell+act_offset+(Ny-1)*stepY-1.4))
         	#*************************************Metal3 Contact***************************************************************************************************
         	dbCreateRect(self,metal3_layer_drawing, Box(xbeg_act+0.96-0.12,ybeg_pwell-act_offset+met1_thick+1.92-0.6, xend_act+(Nx-1)*stepX-0.93+0.09,ybeg_pwell-act_offset+6.22-0.6))
         	dbCreateRect(self,metal3_layer_drawing, Box(xbeg_act+0.96-0.12,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-5.1, xend_act+(Nx-1)*stepX-0.93+0.09,yend_pwell+act_offset+(Ny-1)*stepY-1.4))
         	#***************************************************Metal4 Contact************************************************************************************
         	dbCreateRect(self,metal4_layer_drawing, Box(xbeg_pwell,ybeg_poly-ymet2_offset+0.07, xbeg_act-0.19,yend_temp-ymet2_offset+(Ny-1)*stepY+0.5))
         	#***************************************************Metal5 Contact**************************************************************************************
         	dbCreateRect(self, metal5_layer_drawing, Box(xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-4.5, yMet1-0.31, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+5.5, yMet2+(Ny-1)*stepY-SDcont_offset+0.54))
         	for yindex in range(int(math.floor(Ny))):
         		for xindex in range(int(math.floor(Nx))):
         			#******************************Metal1************************************************************************
         			dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-3.9+0.03, ybeg_poly-act_offset+0.15+1.23, xcont_end+cont_metal1_over+xindex*stepX-3.7-0.03, yend_poly+act_offset+(Ny-1)*stepY-0.15-1.23))
         			dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.6, ybeg_poly-act_offset+0.15+1.23, xcont_end+cont_metal1_over+source_offset+xindex*stepX-3.46, yend_poly+act_offset+(Ny-1)*stepY-0.15-1.23))
         			if RF==1:
         				dbCreateRect(self,metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-8.45,yend_pwell+act_offset+(Ny-1)*stepY+0.15-5.5, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-6.52,yend_pwell+act_offset+(Ny-1)*stepY+0.85-5.46))
         				dbCreateRect(self,metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-8.45,ybeg_pwell-act_offset+met1_thick-1.15+5.42, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-6.52,ybeg_pwell-act_offset+met1_thick-0.45+5.42))
         			
         			#*******************************Metal2****************************************************************************
         			dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-3.9+0.03, ybeg_pwell-act_offset+met1_thick+2.2, xcont_end+cont_metal1_over+xindex*stepX-3.7-0.03, yend_pwell+act_offset+(Ny-1)*stepY-2.8))
         			dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.6, ybeg_pwell-act_offset+met1_thick+2, xcont_end+cont_metal1_over+source_offset+xindex*stepX-3.46, yend_pwell+act_offset+(Ny-1)*stepY-2.8))
         			if RF==1:
         				dbCreateRect(self,metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-8.45,yend_pwell+act_offset+(Ny-1)*stepY+0.15-5.5, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-6.52,yend_pwell+act_offset+(Ny-1)*stepY+0.85-5.46))
         				dbCreateRect(self,metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-8.45,ybeg_pwell-act_offset+met1_thick-1.15+5.42, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-6.52,ybeg_pwell-act_offset+met1_thick-0.45+5.42))
         				contactArray(self, 0, via1_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-8.4,yend_pwell+act_offset+(Ny-1)*stepY+0.13-5.5, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-6.57,yend_pwell+act_offset+(Ny-1)*stepY+0.87-5.46, 0.0, cont_Activ_overRec, 0.19, 0.22)
         				contactArray(self, 0, via1_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-8.4,ybeg_pwell-act_offset+met1_thick-1.17+5.42, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-6.57,ybeg_pwell-act_offset+met1_thick-0.43+5.42, 0.0, cont_Activ_overRec, 0.19, 0.22)
         			#*****************************************Metal3*******************************************************************
         			dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-3.9+0.03, ybeg_pwell-act_offset+met1_thick+2.2, xcont_end+cont_metal1_over+xindex*stepX-3.7-0.03, yend_pwell+act_offset+(Ny-1)*stepY-2.8))
         			dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.6, ybeg_pwell-act_offset+met1_thick+2, xcont_end+cont_metal1_over+source_offset+xindex*stepX-3.46, yend_pwell+act_offset+(Ny-1)*stepY-2.8))
         			if RF==1:
         				dbCreateRect(self,metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,ybeg_pwell-act_offset+met1_thick+1.17+0.215, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45+0.29,ybeg_pwell-act_offset+6.17-0.915))
         				dbCreateRect(self,metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-5.16+0.215, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45+0.29,yend_pwell+act_offset+(Ny-1)*stepY-1.46-0.215))
         				contactArray(self, 0, via2_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,ybeg_pwell-act_offset+met1_thick+1.15+0.215, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45+0.29,ybeg_pwell-act_offset+6.19-0.915, 0.0, cont_Activ_overRec, 0.19, 0.22)
         				contactArray(self, 0, via2_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-5.18+0.215, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45+0.29,yend_pwell+act_offset+(Ny-1)*stepY-1.44-0.215, 0.0, cont_Activ_overRec, 0.19, 0.22)
         			#*****************************Metal4*****************************************************************************************************
         			dbCreateRect(self, metal4_layer_drawing, Box(xbeg_act-0.9, ybeg_poly-ymet2_offset+yindex*stepY+0.07, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-0.025, ybeg_temp+ymet2_offset+yindex*stepY+0.14))
         			dbCreateRect(self, metal4_layer_drawing, Box(xbeg_act-0.9, yend_poly+ymet2_offset+(Ny-1)*stepY-0.17, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-0.025, yend_temp-ymet2_offset+(Ny-1)*stepY-0.02))
         			#********************************Metal5***************************************************************************************************
         			dbCreateRect(self, metal5_layer_drawing, Box(xbeg_act+4.1, yMet1+yindex*stepY-0.21, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+3.0, yMet2+yindex*stepY-SDcont_offset+0.44))
         
